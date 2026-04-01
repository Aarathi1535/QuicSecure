from django.shortcuts import render,redirect
from Main.models import*
from User.models import*
from Admins.models import *
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
import os
import shutil
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, r2_score
from .models import LR,RF,SVM,KNN
import joblib
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier


#gradient boost machine algo for getting acc ,precession , recall , f1 score
# Create your views here.
def adminlogout(req):
    messages.info(req,'You are logged out...!')
    return redirect('index')

def usergraph(req):
    # Count feedback by sentiment category
    vp = Feedback.objects.filter(Sentiment='Very Positive').count()
    p = Feedback.objects.filter(Sentiment='Positive').count()
    ne = Feedback.objects.filter(Sentiment='Neutral').count()
    n = Feedback.objects.filter(Sentiment='Negative').count()
    vn = Feedback.objects.filter(Sentiment='Very Negative').count()
    
    context = {
        'vp': vp,
        'p': p,
        'ne': ne,
        'n': n,
        'vn': vn
    }
    return render(req, 'admin/user-graph.html', context)
def admindashboard(req):
    all_users_count =  User.objects.all().count()
    pending_users_count = User.objects.filter(User_Status = 'Pending').count()
    rejected_users_count = User.objects.filter(User_Status = 'removed').count()
    accepted_users_count =User.objects.filter(User_Status = 'accepted').count()
    Feedbacks_users_count= Feedback.objects.all().count()
    user_uploaded_images =Dataset.objects.all().count()
    return render(req,'admin/admin-dashboard.html',{'a' : all_users_count, 'b' : pending_users_count, 'c' : rejected_users_count, 'd' : accepted_users_count, 'e':Feedbacks_users_count, 'f':user_uploaded_images})

def pendingusers(req):
    pending = User.objects.filter(User_Status = 'Pending')
    paginator = Paginator(pending, 5) 
    page_number = req.GET.get('page')
    post = paginator.get_page(page_number)
    return render(req,'admin/admin-pending-users.html', { 'user' : post})

def delete_user(req, id):
    User.objects.get(User_id = id).delete()
    messages.warning(req, 'User was Deleted..!')
    return redirect('manageusers')

def accept_user(req, id):
    status_update = User.objects.get(User_id = id)
    status_update.User_Status = 'accepted'
    status_update.save()
    messages.success(req, 'User was accepted..!')
    return redirect('pendingusers')

def manageusers(req):
    manage_users  = User.objects.all()
    paginator = Paginator(manage_users, 5)
    page_number = req.GET.get('page')
    post = paginator.get_page(page_number)
    return render(req, 'admin/admin-manage-users.html', {"allu" : manage_users, 'user' : post})

def reject_user(req, id):
    status_update2 = User.objects.get(User_id = id)
    status_update2.User_Status = 'removed'
    status_update2.save()
    messages.warning(req, 'User was Rejected..!')
    return redirect('pendingusers')

def admin_datasetupload(req):
    return render(req,'admin/admin-upload-dataset.html')
def admin_dataset_btn(req):
    messages.success(req, 'Dataset uploaded successfully..!')
    return redirect('admin_datasetupload')

def adminfeedback(req):
    feed =Feedback.objects.all()
    return render(req,'admin/user-feedback.html', {'back':feed})

def adminsentiment(req):
    fee = Feedback.objects.all()
    return render(req,'admin/user-sentiment.html' , {'cat':fee})


def RF_alg(req):
  return render(req,'admin/RF_alg.html')

def LR_alg(req):
  return render(req,'admin/LR_alg.html')

def SVM_alg(req):
  return render(req,'admin/SVM_alg.html')

def KNN_alg(req):
  return render(req,'admin/KNN_alg.html')


    # Fetch the latest r2_score for each model
def admingraph(req):

    rf_details = RF.objects.last()
    svm_details = SVM.objects.last()
    lr_details = LR.objects.last()
    knn_details = KNN.objects.last()

    RF1 = rf_details.r2_score if rf_details else 0
    SVM1 = svm_details.r2_score if svm_details else 0
    LR1 = lr_details.r2_score if lr_details else 0
    KNN1 = knn_details.r2_score if knn_details else 0

    return render(req, 'admin/admin-graph-analysis.html', {
        'RF': RF1,
        'LR': LR1,
        'SVM': SVM1,
        'KNN': KNN1
    })




# Load and preprocess the dataset
def load_data():
    data = pd.read_csv('dataset/larger_network_traffic_dataset.csv')
    dos_threshold = data['Packets_Per_Second'].quantile(0.9)
    data['Label'] = (data['Packets_Per_Second'] > dos_threshold).astype(int)
    X = data[['Average_Rate_of_Change', 'Bytes_Per_Second', 'Packets_Per_Second']]
    y = data['Label']
    return X, y

# Function to train Random Forest
def RF_btn(req):
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Save model and scaler
    with open("random_forest.pkl", "wb") as model_file:
        pickle.dump(model, model_file)
    with open("scaler.pkl", "wb") as scaler_file:
        pickle.dump(scaler, scaler_file)

    # Evaluate the model
    y_pred_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    mse = round(mean_squared_error(y_test, y_pred_prob), 4)
    rmse = round(mean_squared_error(y_test, y_pred_prob), 4)
    r2 = round(r2_score(y_test, y_pred_prob), 4)
     # Prepare data to display
    results = {
        "mean_squared_error": mse,
        "rmse": rmse,
        "r2_score": r2,
        "actual": [int(x) for x in y_test[:50]],
        "predicted": [int(x) for x in y_pred[:50]],
    }

    # Save metrics in the database
    RF.objects.create(
        name="RF Antenna Structure Prediction",
        mean_squared_error=mse,
        rmse=rmse,
        r2_score=r2,
        
    )

    data = RF.objects.last()
  # Render the template with both results and saved database data
    return render(req, 'admin/RF_alg.html',results)


# Load and preprocess the dataset


# Function to train Support Vector Machine
def SVM_btn(req):
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = SVC(probability=True, random_state=42)
    model.fit(X_train, y_train)

    # Save model and scaler
    with open("svm.pkl", "wb") as model_file:
        pickle.dump(model, model_file)
    with open("scaler.pkl", "wb") as scaler_file:
        pickle.dump(scaler, scaler_file)

    # Evaluate the model
    y_pred_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    mse = round(mean_squared_error(y_test, y_pred_prob), 4)
    rmse = round(mean_squared_error(y_test, y_pred_prob), 4)
    r2 = round(r2_score(y_test, y_pred_prob), 4)

     # Prepare data to display
    results = {
        "mean_squared_error": mse,
        "rmse": rmse,
        "r2_score": r2,
        "actual": [int(x) for x in y_test[:50]],
        "predicted": [int(x) for x in y_pred[:50]],
    }
    # Save metrics in the database
    SVM.objects.create(
        name="RF Antenna Structure Prediction",
        mean_squared_error=mse,
        rmse=rmse,
        r2_score=r2,
        
    )

    data = SVM.objects.last()
  # Render the template with both results and saved database data
    return render(req, 'admin/SVM_alg.html',results)

    
# Load and preprocess the dataset

# Function to train Logistic Regression
def LR_btn(req):
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = LogisticRegression(random_state=42)
    model.fit(X_train, y_train)

    # Save model and scaler
    with open("logistic_regression.pkl", "wb") as model_file:
        pickle.dump(model, model_file)
    with open("scaler.pkl", "wb") as scaler_file:
        pickle.dump(scaler, scaler_file)

    # Evaluate the model
    y_pred_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    mse = round(mean_squared_error(y_test, y_pred_prob), 4)
    rmse = round(mean_squared_error(y_test, y_pred_prob), 4)
    r2 = round(r2_score(y_test, y_pred_prob), 4)

      # Prepare data to display
    results = {
        "mean_squared_error": mse,
        "rmse": rmse,
        "r2_score": r2,
        "actual": [int(x) for x in y_test[:50]],
        "predicted": [int(x) for x in y_pred[:50]],
    }
    # Save metrics in the database
    LR.objects.create(
        name="RF Antenna Structure Prediction",
        mean_squared_error=mse,
        rmse=rmse,
        r2_score=r2,
        
    )

    data = LR.objects.last()
  # Render the template with both results and saved database data
    return render(req, 'admin/LR_alg.html',results)

    

# Function to train K-Nearest Neighbors
def KNN_btn(req):
    X, y = load_data()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    model = KNeighborsClassifier(n_neighbors=5)
    model.fit(X_train, y_train)

    # Save model and scaler
    with open("knn.pkl", "wb") as model_file:
        pickle.dump(model, model_file)
    with open("scaler.pkl", "wb") as scaler_file:
        pickle.dump(scaler, scaler_file)

    # Evaluate the model
    y_pred_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)
    mse = round(mean_squared_error(y_test, y_pred_prob), 4)
    rmse = round(mean_squared_error(y_test, y_pred_prob), 4)
    r2 = round(r2_score(y_test, y_pred_prob), 4)

       # Prepare data to display
    results = {
        "mean_squared_error": mse,
        "rmse": rmse,
        "r2_score": r2,
        "actual": [int(x) for x in y_test[:50]],
        "predicted": [int(x) for x in y_pred[:50]],
    }
    # Save metrics in the database
    KNN.objects.create(
        name="KNN Antenna Structure Prediction",
        mean_squared_error=mse,
        rmse=rmse,
        r2_score=r2,
        
    )

    data = KNN.objects.last()
  # Render the template with both results and saved database data
    return render(req, 'admin/KNN_alg.html',results)



    
   


    




















