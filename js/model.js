const FAILURE_MODEL = {
  encode(form) {
    const f = {}; MODEL_DATA.features.forEach(feat => { f[feat] = 0; });
    f['age'] = parseInt(form.age) || 16;
    f['grade'] = parseInt(form.grade) || 10;
    f['attendance'] = parseFloat(form.attendance) || 0;
    f['cat1'] = parseFloat(form.cat1) || 0;
    f['cat2'] = parseFloat(form.cat2) || 0;
    f['cat3'] = parseFloat(form.cat3) || 0;
    f['cat_avg'] = (f['cat1'] + f['cat2'] + f['cat3']) / 3;
    f['assignments_pct'] = parseFloat(form.assignments_pct) || 0;
    f['behavior_score'] = parseFloat(form.behavior_score) || 5;
    f['study_hours_week'] = parseFloat(form.study_hours_week) || 0;
    f['previous_grade'] = parseFloat(form.previous_grade) || 0;
    f['extracurricular'] = parseInt(form.extracurricular) || 0;
    f['total_score'] = f['cat1'] + f['cat2'] + f['cat3'];
    f['attendance_x_assign'] = f['attendance'] * f['assignments_pct'] / 100;
    f['cat_x_study'] = f['cat_avg'] * f['study_hours_week'] / 10;
    f['gender_Male'] = form.gender === 'Male' ? 1 : 0;
    f['gender_Female'] = form.gender === 'Female' ? 1 : 0;
    f[`parent_ed_${form.parent_education}`] = 1;
    f[`dept_${form.department}`] = 1;
    f[`income_${form.family_income}`] = 1;
    f[`distance_${form.distance}`] = 1;
    return f;
  },

  predict(form) {
    const enc = this.encode(form);
    const features = MODEL_DATA.features;
    const mean = MODEL_DATA.scaler_mean, std = MODEL_DATA.scaler_std;
    const coef = MODEL_DATA.coef, intercept = MODEL_DATA.intercept;
    const scaled = features.map((feat, i) => std[i] > 0 ? (enc[feat] - mean[i]) / std[i] : 0);
    let score = intercept;
    scaled.forEach((val, i) => { score += val * coef[i]; });
    const proba = 1 / (1 + Math.exp(-score));
    const failProb = Math.round(proba * 10000) / 100;
    const atRisk = proba >= 0.5;

    let riskLevel, riskColor;
    if (failProb >= 70) { riskLevel = 'High'; riskColor = '#f85149'; }
    else if (failProb >= 40) { riskLevel = 'Medium'; riskColor = '#d29922'; }
    else { riskLevel = 'Low'; riskColor = '#3fb950'; }

    const warnings = [];
    if (form.attendance < 75) warnings.push('Attendance below 75%');
    if (form.cat1 < 20) warnings.push('CAT 1 score very low');
    if (form.cat2 < 20) warnings.push('CAT 2 score very low');
    if (form.cat3 < 20) warnings.push('CAT 3 score very low');
    if (form.assignments_pct < 60) warnings.push('Assignment completion below 60%');
    if (form.behavior_score < 5) warnings.push('Behavior score below 5');
    if (form.study_hours_week < 5) warnings.push('Study hours below 5/week');
    if (form.previous_grade < 50) warnings.push('Previous grade below 50%');

    const strengths = [];
    if (form.attendance > 90) strengths.push('Excellent attendance');
    if (form.cat1 > 35) strengths.push('Strong CAT 1');
    if (form.cat2 > 35) strengths.push('Strong CAT 2');
    if (form.cat3 > 35) strengths.push('Strong CAT 3');
    if (form.assignments_pct > 85) strengths.push('High assignment completion');
    if (form.study_hours_week > 15) strengths.push('Dedicated study hours');

    return {
      failProbability: failProb,
      passProbability: Math.round((1-proba)*10000)/100,
      atRisk: atRisk,
      riskLevel: riskLevel,
      riskColor: riskColor,
      prediction: atRisk ? 'At Risk' : 'On Track',
      warnings: warnings,
      strengths: strengths,
      rawScore: Math.round(score*1000)/1000
    };
  }
};
