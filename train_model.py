import json, random, csv, os, math
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split

random.seed(42)
np.random.seed(42)

genders = ['Male', 'Female']
parent_education = ['None', 'Primary', 'Secondary', 'Diploma', 'Degree', 'Masters']
subjects = ['Math', 'Science', 'English', 'History', 'Computer']
departments = ['Science', 'Arts', 'Commerce']

def generate_students(n=2000):
    data = []
    for _ in range(n):
        sid = 'STU' + str(random.randint(10000, 99999))
        name = random.choice(['Alice','Bob','Charlie','Diana','Eve','Frank','Grace','Henry','Iris','Jack','Kate','Leo','Mia','Noah','Olivia','Paul','Quinn','Rosa','Sam','Tina','Uma','Vera','Will','Xena','Yuki','Zara','Aman','Bina','Chad','Dolly'])
        gender = random.choice(genders)
        age = random.randint(14, 20)
        grade = random.choice([9, 10, 11, 12])
        department = random.choice(departments)
        parent_ed = random.choice(parent_education)

        attendance = random.randint(40, 100)
        cat1 = random.randint(10, 50)
        cat2 = random.randint(10, 50)
        cat3 = random.randint(10, 50)
        assignments = random.randint(30, 100)
        behavior = random.randint(3, 10)
        study_hours = random.randint(1, 30)
        previous_grade = random.randint(40, 100)
        extracurricular = random.choice([0, 1])
        family_income = random.choice(['Low', 'Medium', 'High'])
        distance = random.choice(['Near', 'Medium', 'Far'])

        fail_prob = 0.05
        if attendance < 75: fail_prob += 0.25
        elif attendance < 85: fail_prob += 0.1
        if cat1 < 20: fail_prob += 0.15
        if cat2 < 20: fail_prob += 0.15
        if cat3 < 20: fail_prob += 0.15
        if assignments < 60: fail_prob += 0.2
        elif assignments < 75: fail_prob += 0.1
        if behavior < 5: fail_prob += 0.15
        if study_hours < 5: fail_prob += 0.15
        if previous_grade < 50: fail_prob += 0.2
        elif previous_grade < 65: fail_prob += 0.1
        if parent_ed in ['None', 'Primary']: fail_prob += 0.08
        if distance == 'Far': fail_prob += 0.05

        avg_cat = (cat1 + cat2 + cat3) / 3
        if avg_cat > 35: fail_prob -= 0.1
        if attendance > 90: fail_prob -= 0.1
        if study_hours > 15: fail_prob -= 0.08

        fail_prob = max(0.01, min(0.98, fail_prob))
        result = 'Fail' if random.random() < fail_prob else 'Pass'

        data.append({
            'student_id': sid, 'name': name, 'gender': gender, 'age': age,
            'grade': grade, 'department': department, 'parent_education': parent_ed,
            'attendance': attendance, 'cat1': cat1, 'cat2': cat2, 'cat3': cat3,
            'assignments_pct': assignments, 'behavior_score': behavior,
            'study_hours_week': study_hours, 'previous_grade': previous_grade,
            'extracurricular': extracurricular, 'family_income': family_income,
            'distance': distance, 'result': result
        })

    return data

def encode(row):
    f = {}
    f['age'] = row['age']
    f['grade'] = row['grade']
    f['attendance'] = row['attendance']
    f['cat1'] = row['cat1']
    f['cat2'] = row['cat2']
    f['cat3'] = row['cat3']
    f['cat_avg'] = (row['cat1'] + row['cat2'] + row['cat3']) / 3
    f['assignments_pct'] = row['assignments_pct']
    f['behavior_score'] = row['behavior_score']
    f['study_hours_week'] = row['study_hours_week']
    f['previous_grade'] = row['previous_grade']
    f['extracurricular'] = row['extracurricular']
    f['total_score'] = row['cat1'] + row['cat2'] + row['cat3']
    f['attendance_x_assign'] = row['attendance'] * row['assignments_pct'] / 100
    f['cat_x_study'] = ((row['cat1']+row['cat2']+row['cat3'])/3) * row['study_hours_week'] / 10
    f['gender_Male'] = 1 if row['gender'] == 'Male' else 0
    f['gender_Female'] = 1 if row['gender'] == 'Female' else 0
    for ed in ['None','Primary','Secondary','Diploma','Degree','Masters']:
        f[f'parent_ed_{ed}'] = 1 if row['parent_education'] == ed else 0
    for d in ['Science','Arts','Commerce']:
        f[f'dept_{d}'] = 1 if row['department'] == d else 0
    for inc in ['Low','Medium','High']:
        f[f'income_{inc}'] = 1 if row['family_income'] == inc else 0
    for dist in ['Near','Medium','Far']:
        f[f'distance_{dist}'] = 1 if row['distance'] == dist else 0
    return f

def feature_names():
    n = ['age','grade','attendance','cat1','cat2','cat3','cat_avg','assignments_pct','behavior_score','study_hours_week','previous_grade','extracurricular','total_score','attendance_x_assign','cat_x_study','gender_Male','gender_Female']
    for ed in ['None','Primary','Secondary','Diploma','Degree','Masters']: n.append(f'parent_ed_{ed}')
    for d in ['Science','Arts','Commerce']: n.append(f'dept_{d}')
    for inc in ['Low','Medium','High']: n.append(f'income_{inc}')
    for dist in ['Near','Medium','Far']: n.append(f'distance_{dist}')
    return n

def train_and_export():
    data = generate_students(2000)
    os.makedirs('data', exist_ok=True)
    with open('data/student_dataset.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)

    features = feature_names()
    X, y = [], []
    for row in data:
        enc = encode(row)
        X.append([enc[f] for f in features])
        y.append(1 if row['result'] == 'Fail' else 0)

    X = np.array(X); y = np.array(y)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    models = {
        'Logistic Regression': LogisticRegression(max_iter=2000, class_weight='balanced', random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=150, max_depth=15, class_weight='balanced', random_state=42),
        'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42)
    }

    best_model = None; best_f1 = 0
    for name, model in models.items():
        model.fit(X_train_s, y_train)
        yp = model.predict(X_test_s)
        acc = accuracy_score(y_test, yp)
        prec = precision_score(y_test, yp)
        rec = recall_score(y_test, yp)
        f1 = f1_score(y_test, yp)
        print(f"{name}: Acc={acc:.4f}, Prec={prec:.4f}, Rec={rec:.4f}, F1={f1:.4f}")
        if f1 > best_f1:
            best_f1 = f1
            best_model = model

    print(f"\nBest: {type(best_model).__name__}")

    lr = LogisticRegression(max_iter=2000, class_weight='balanced', random_state=42)
    lr.fit(X_train_s, y_train)

    export = {
        'features': features,
        'coef': lr.coef_.tolist()[0],
        'intercept': float(lr.intercept_[0]),
        'scaler_mean': scaler.mean_.tolist(),
        'scaler_std': scaler.scale_.tolist()
    }
    with open('js/model_data.js', 'w', encoding='utf-8') as f:
        f.write('const MODEL_DATA = ')
        json.dump(export, f)
        f.write(';\n')

    print(f"Exported {len(features)} features")
    print(f"Pass rate: {(1-sum(y)/len(y))*100:.1f}%, Fail rate: {sum(y)/len(y)*100:.1f}%")

if __name__ == '__main__':
    train_and_export()
