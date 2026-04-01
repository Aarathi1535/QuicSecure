from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from Main import views as main_views
from User import views as user_views
from Admins import views as admin_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main
    path('', main_views.index, name='index'),
    path('contact', main_views.Contact, name='contact'),
    path('register', main_views.UserRegister, name='register'),
    path('admin', main_views.AdminLogin, name='admin'),
    path('login', main_views.UserLogin, name='login'),
    path('about', main_views.about, name='about'),

    # User
    path('userdashboard', user_views.userdashboard, name='userdashboard'),
    path('profile', user_views.profile, name='profile'),
    path('userlogout', user_views.userlogout, name='userlogout'),
    path('userfeedbacks', user_views.userfeedbacks, name='userfeedbacks'),
    path('user_prediction', user_views.user_prediction, name='user_prediction'),
    path('user_prediction_result', user_views.user_prediction_result, name='user_prediction_result'),  # NEW

    # Admin
    path('admin-dashboard', admin_views.admindashboard, name='admindashboard'),
    path('pending-users', admin_views.pendingusers, name='pendingusers'),
    path('manage-users', admin_views.manageusers, name='manageusers'),
    path('admin-graph', admin_views.admingraph, name='admingraph'),
    path('admin-feedback', admin_views.adminfeedback, name='adminfeedback'),
    path('adminsentiment', admin_views.adminsentiment, name='adminsentiment'),
    path('user-graph', admin_views.usergraph, name='usergraph'),
    path('adminlogout', admin_views.adminlogout, name='adminlogout'),
    path('accept-user/<int:id>', admin_views.accept_user, name='accept_user'),
    path('reject-user/<int:id>', admin_views.reject_user, name='reject'),
    path('delete-user/<int:id>', admin_views.delete_user, name='delete_user'),
    path('admin-datasetupload', admin_views.admin_datasetupload, name='admin_datasetupload'),
    path('admin_dataset_btn', admin_views.admin_dataset_btn, name='admin_dataset_btn'),

    path('RF_alg/', admin_views.RF_alg, name='RF_alg'),
    path('LR_alg/', admin_views.LR_alg, name='LR_alg'),
    path('LR_btn/', admin_views.LR_btn, name='LR_btn'),
    path('RF_btn/', admin_views.RF_btn, name='RF_btn'),
    path('SVM_alg/', admin_views.SVM_alg, name='SVM_alg'),
    path('SVM_btn/', admin_views.SVM_btn, name='SVM_btn'),
    path('KNN_alg/', admin_views.KNN_alg, name='KNN_alg'),
    path('KNN_btn/', admin_views.KNN_btn, name='KNN_btn'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
