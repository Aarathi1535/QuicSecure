from django.shortcuts import render, redirect
from Main.models import *
from User.models import Feedback, Dataset
from Admins.models import *
from django.contrib import messages
import time
from django.core.paginator import Paginator
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from django.core.files.storage import default_storage
from django.conf import settings
import numpy as np
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import User, Feedback
from django.shortcuts import render
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np
import pickle


def userdashboard(req):
    images_count = User.objects.all().count()
    print(images_count)
    user_id = req.session["User_id"]
    user = User.objects.get(User_id=user_id)
    context = {
        "la": user   # 👈 THIS is the fix
    }
    return render(req, 'user/user-dashboard.html',context)


def profile(req):
    user_id = req.session["User_id"]
    user = User.objects.get(User_id=user_id)
    if req.method == 'POST':
        user_name = req.POST.get('userName')
        user_age = req.POST.get('userAge')
        user_phone = req.POST.get('userPhNum')
        user_email = req.POST.get('userEmail')
        user_address = req.POST.get("userAddress")

        user.Full_name = user_name
        user.Age = user_age
        user.Address = user_address
        user.Phone_Number = user_phone
        user.Email = user_email

        if len(req.FILES) != 0:
            image = req.FILES['profilepic']
            user.Image = image
            user.Full_name = user_name
            user.Age = user_age
            user.Address = user_address
            user.Phone_Number = user_phone
            user.Email = user_email
            user.Address = user_address
            user.save()
            messages.success(req, 'Updated Successfully...!')
        else:
            user.Full_name = user_name
            user.Age = user_age
            user.save()
            messages.success(req, 'Updated Successfully...!')

    context = {"i": user}
    return render(req, 'user/user-profile.html', context)


def userlogout(req):
    user_id = req.session["User_id"]
    user = User.objects.get(User_id=user_id)
    t = time.localtime()
    user.Last_Login_Time = t
    current_time = time.strftime('%H:%M:%S', t)
    user.Last_Login_Time = current_time
    current_date = time.strftime('%Y-%m-%d')
    user.Last_Login_Date = current_date
    user.save()
    messages.info(req, 'You are logged out..')
    return redirect('index')


def userfeedbacks(req):
    id = req.session["User_id"]
    uusser = User.objects.get(User_id=id)
    if req.method == "POST":
        rating = req.POST.get("rating")
        review = req.POST.get("review")
        if not rating:
            messages.info(req, 'give rating')
            return redirect('userfeedbacks')
        sid = SentimentIntensityAnalyzer()
        score = sid.polarity_scores(review)
        sentiment = None
        if score['compound'] > 0 and score['compound'] <= 0.5:
            sentiment = 'positive'
        elif score['compound'] >= 0.5:
            sentiment = 'very positive'
        elif score['compound'] < -0.5:
            sentiment = 'very negative'
        elif score['compound'] < 0 and score['compound'] >= -0.5:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        Feedback.objects.create(Rating=rating, Review=review, Sentiment=sentiment, Reviewer=uusser)
        messages.success(req, 'Feedback recorded')
        return redirect('userfeedbacks')
    return render(req, 'user/user-feedbacks.html')


def rf_algorithm_view(request):
    file_path = 'D:/Antenna_strc_pred/Antenna_str_pred/Dataset/dataset_antenna.csv'
    target_column = 's11(dB)'

    data = pd.read_csv(file_path)

    if target_column not in data.columns:
        return render(request, 'user/user-Antenna-str-pre.html', {"error": f"Column '{target_column}' not found in the dataset."})

    X = data.drop(columns=[target_column])
    y = data[target_column]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    rf_params = {'n_estimators': [50, 100, 150], 'max_depth': [None, 10, 20, 30]}
    rf_grid = GridSearchCV(RandomForestRegressor(random_state=42), rf_params, cv=5, scoring='neg_mean_squared_error')
    rf_grid.fit(X_train, y_train)
    rf_best = rf_grid.best_estimator_

    context = {}

    if request.method == 'POST':
        try:
            freq = float(request.POST.get('freq'))
            length_of_patch = float(request.POST.get('length_of_patch'))
            width_of_patch = float(request.POST.get('width_of_patch'))
            slot_length = float(request.POST.get('slot_length'))
            slot_width = float(request.POST.get('slot_width'))

            new_antenna_structure = {
                'Freq(GHz)': freq,
                'length of patch in mm': length_of_patch,
                'width of patch in mm': width_of_patch,
                'Slot length in mm': slot_length,
                'slot width in mm': slot_width,
            }

            new_antenna_df = pd.DataFrame([new_antenna_structure])
            rf_predictions = rf_best.predict(new_antenna_df)

            rf_predictions = rf_best.predict(X_test)
            mse = mean_squared_error(y_test, rf_predictions)
            rmse = np.sqrt(mse)
            r2 = r2_score(y_test, rf_predictions)

            cv_scores = cross_val_score(rf_best, X, y, cv=5, scoring='neg_mean_squared_error')
            cv_mse = -cv_scores.mean()
            cv_rmse = np.sqrt(cv_mse)

            context.update({
                'mse': mse,
                'rmse': rmse,
                'r2_score': r2,
                'cv_mse': cv_mse,
                'cv_rmse': cv_rmse,
                'rf_prediction': rf_predictions[0],
                'model_name': 'Random Forest Regressor (Best)'
            })

        except ValueError:
            context['error'] = "Invalid input. Please enter numeric values for all fields."

        return render(request, 'user/user-Antenna-str-pre.html', context)
    return render(request, 'user/user-Antenna-str-pre.html')


# ─── Load model and scaler ────────────────────────────────────────────────────

def load_model_and_scaler():
    with open("random_forest.pkl", "rb") as model_file:
        model = pickle.load(model_file)
    with open("scaler.pkl", "rb") as scaler_file:
        scaler = pickle.load(scaler_file)
    return model, scaler


# ─── User Prediction (Form Page) ─────────────────────────────────────────────

def user_prediction(request):
    if request.method == 'POST':
        try:
            # Get user input from the form
            average_rate_of_change = float(request.POST.get('average_rate_of_change'))
            bytes_per_second = float(request.POST.get('bytes_per_second'))
            packets_per_second = float(request.POST.get('packets_per_second'))

            # Load model and scaler
            model, scaler = load_model_and_scaler()

            # Prepare the input data for prediction
            user_input = pd.DataFrame({
                'Average_Rate_of_Change': [average_rate_of_change],
                'Bytes_Per_Second': [bytes_per_second],
                'Packets_Per_Second': [packets_per_second]
            })

            # Scale the input data
            user_input_scaled = scaler.transform(user_input)

            # Make prediction
            prediction = model.predict(user_input_scaled)
            probability = model.predict_proba(user_input_scaled)[0]

            # Interpret the prediction
            prediction_label = 'DoS Attack' if prediction[0] == 1 else 'Normal Traffic'

            # Save results to session and redirect to result page
            request.session['prediction'] = prediction_label
            request.session['average_rate_of_change'] = average_rate_of_change
            request.session['bytes_per_second'] = bytes_per_second
            request.session['packets_per_second'] = packets_per_second
            request.session['prob_normal'] = float(probability[0])
            request.session['prob_attack'] = float(probability[1])

            return redirect('user_prediction_result')  # ← Redirects to result page

        except ValueError:
            return render(request, 'user/user_prediction.html', {'error': "Invalid input. Please enter numeric values."})

    return render(request, 'user/user_prediction.html')


# ─── User Prediction Result Page ─────────────────────────────────────────────

def user_prediction_result(request):
    context = {
        'prediction': request.session.get('prediction'),
        'average_rate_of_change': request.session.get('average_rate_of_change'),
        'bytes_per_second': request.session.get('bytes_per_second'),
        'packets_per_second': request.session.get('packets_per_second'),
        'prob_normal': request.session.get('prob_normal'),
        'prob_attack': request.session.get('prob_attack'),
    }
    return render(request, 'user/user_prediction_result.html', context)
