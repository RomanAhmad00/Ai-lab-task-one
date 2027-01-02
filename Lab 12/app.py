from flask import Flask, request, render_template_string
import joblib
import pandas as pd

app = Flask(__name__)
model = joblib.load("model.pkl")

page = """
<!DOCTYPE html>
<html>
<head>
<title>Insurance Charges Prediction</title>
<style>
body { font-family: Arial, sans-serif; background: #f2f5f9; margin: 0; padding: 30px; }
.box { max-width: 450px; margin: auto; background: white; padding: 25px; border-radius: 10px; }
h2 { text-align: center; color: #1f4e79; }
label { display: block; margin-top: 12px; font-weight: bold; }
input, select { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
button { width: 100%; padding: 10px; margin-top: 18px; background: #1f4e79; color: white; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; }
.result { margin-top: 18px; padding: 12px; background: #e8f3e8; border-radius: 5px; text-align: center; font-size: 18px; }
.error { margin-top: 18px; padding: 12px; background: #fbe8e8; border-radius: 5px; text-align: center; color: #a33; }
</style>
</head>
<body>
<div class="box">
<h2>Insurance Charges Prediction</h2>
<form method="post">
<label>Age</label>
<input type="text" name="age" value="{{ age }}">
<label>BMI</label>
<input type="text" name="bmi" value="{{ bmi }}">
<label>Children</label>
<input type="text" name="children" value="{{ children }}">
<label>Sex</label>
<select name="sex">
<option value="female" {% if sex == "female" %}selected{% endif %}>Female</option>
<option value="male" {% if sex == "male" %}selected{% endif %}>Male</option>
</select>
<label>Smoker</label>
<select name="smoker">
<option value="no" {% if smoker == "no" %}selected{% endif %}>No</option>
<option value="yes" {% if smoker == "yes" %}selected{% endif %}>Yes</option>
</select>
<label>Region</label>
<select name="region">
<option value="northeast" {% if region == "northeast" %}selected{% endif %}>Northeast</option>
<option value="northwest" {% if region == "northwest" %}selected{% endif %}>Northwest</option>
<option value="southeast" {% if region == "southeast" %}selected{% endif %}>Southeast</option>
<option value="southwest" {% if region == "southwest" %}selected{% endif %}>Southwest</option>
</select>
<button type="submit">Predict</button>
</form>
{% if prediction %}
<div class="result">Predicted Charges: {{ prediction }}</div>
{% endif %}
{% if error %}
<div class="error">{{ error }}</div>
{% endif %}
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    error = None
    age = ""
    bmi = ""
    children = ""
    sex = "female"
    smoker = "no"
    region = "northeast"
    if request.method == "POST":
        age = request.form.get("age", "").strip()
        bmi = request.form.get("bmi", "").strip()
        children = request.form.get("children", "").strip()
        sex = request.form.get("sex", "female")
        smoker = request.form.get("smoker", "no")
        region = request.form.get("region", "northeast")
        try:
            age_value = int(age)
            bmi_value = float(bmi)
            children_value = int(children)
            if age_value < 0 or age_value > 120:
                error = "Please enter a valid age between 0 and 120."
            elif bmi_value <= 0 or bmi_value > 80:
                error = "Please enter a valid BMI."
            elif children_value < 0 or children_value > 15:
                error = "Please enter a valid number of children."
            else:
                features = pd.DataFrame([{
                    "age": age_value,
                    "bmi": bmi_value,
                    "children": children_value,
                    "sex_male": 1 if sex == "male" else 0,
                    "smoker_yes": 1 if smoker == "yes" else 0,
                    "region_northwest": 1 if region == "northwest" else 0,
                    "region_southeast": 1 if region == "southeast" else 0,
                    "region_southwest": 1 if region == "southwest" else 0
                }])
                result = model.predict(features)[0]
                prediction = round(float(result), 2)
        except ValueError:
            error = "Please enter numbers only in age, BMI and children fields."
    return render_template_string(page, prediction=prediction, error=error, age=age, bmi=bmi, children=children, sex=sex, smoker=smoker, region=region)

if __name__ == "__main__":
    app.run(debug=True)
