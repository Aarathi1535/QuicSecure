from django.db import models

# Create your models here.
class manage_users_model(models.Model):
    User_id = models.AutoField(primary_key = True)
    user_Profile = models.FileField(upload_to = 'images/')
    User_Email = models.EmailField(max_length = 50)
    User_Status = models.CharField(max_length = 10)
    
    class Meta:
        db_table = 'manage_users'

class RF(models.Model):


    accuracy = models.FloatField(null=True)
    # Fields to store results of Random Forest algorithm
    name = models.CharField(max_length=255)  # Name or description of the model/algorithm
    mean_squared_error = models.FloatField()  # Mean Squared Error of the Random Forest model
    rmse = models.FloatField()                 # Root Mean Squared Error
    r2_score = models.FloatField()             # R² Score
    created_at = models.DateTimeField(auto_now_add=True)  # Auto timestamp when results are created

    def __str__(self):
        return f"Random Forest Results - {self.name}"

    class Meta:
        db_table = 'RF'  # Set the database table name


from django.db import models

class LR(models.Model):
    # Fields to store results of Logistic Regression algorithm
    name = models.CharField(max_length=255)  # Name or description of the model/algorithm
    mean_squared_error = models.FloatField()  # Mean Squared Error of the Logistic Regression model
    rmse = models.FloatField()                 # Root Mean Squared Error
    r2_score = models.FloatField()             # R² Score
    created_at = models.DateTimeField(auto_now_add=True)  # Auto timestamp when results are created

    def __str__(self):
        return f"Logistic Regression Results - {self.name}"

    class Meta:
        db_table = 'LR'  # Set the database table name




class SVM(models.Model):
    # Fields to store results of Support Vector Machine algorithm
    name = models.CharField(max_length=255)  # Name or description of the model/algorithm
    mean_squared_error = models.FloatField()  # Mean Squared Error of the SVM model
    rmse = models.FloatField()                 # Root Mean Squared Error
    r2_score = models.FloatField()             # R² Score
    created_at = models.DateTimeField(auto_now_add=True)  # Auto timestamp when results are created

    def __str__(self):
        return f"Support Vector Machine Results - {self.name}"

    class Meta:
        db_table = 'SVM'  # Set the database table name



from django.db import models

class KNN(models.Model):
    # Fields to store results of K-Nearest Neighbors algorithm
    name = models.CharField(max_length=255)  # Name or description of the model/algorithm
    mean_squared_error = models.FloatField()  # Mean Squared Error of the KNN model
    rmse = models.FloatField()                 # Root Mean Squared Error
    r2_score = models.FloatField()             # R² Score
    created_at = models.DateTimeField(auto_now_add=True)  # Auto timestamp when results are created

    def __str__(self):
        return f"K-Nearest Neighbors Results - {self.name}"

    class Meta:
        db_table = 'KNN'  # Set the database table name



