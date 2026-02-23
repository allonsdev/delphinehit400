import os
import json
import pickle
import pandas as pd
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from .models import *
from django.db.models import Count, Max
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import json
import pandas as pd
from .models import *
from .serializers import *
from .serializers import HealthDataSerializer
from django.http import HttpResponse
import pickle
import pandas as pd
from django.shortcuts import render
from django.http import HttpResponse
# Define the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define dataset and model paths
# DATASET_PATH = os.path.join(BASE_DIR, "ml_models", "pig_health_dataset_balanced.csv")
# MODEL_PATH = os.path.join(BASE_DIR, "ml_models", "pig_health_model.pkl")
# SCALER_PATH = os.path.join(BASE_DIR, "ml_models", "scaler.pkl")

# MODEL_PATH = os.path.join(BASE_DIR, "ml_models", "pig_health_model.pkl")
# SCALER_PATH = os.path.join(BASE_DIR, "ml_models", "scaler.pkl")


# Load the model, scaler, and label encoders
MODEL_PATH = os.path.join(BASE_DIR, "ml_models", "pig_health_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "ml_models", "scaler.pkl")
ENCODERS_PATH = os.path.join(BASE_DIR, "ml_models", "label_encoders.pkl")

# Load the model, scaler, and label encoders once
with open(MODEL_PATH, "rb") as model_file:
    clf = pickle.load(model_file)

with open(SCALER_PATH, "rb") as scaler_file:
    scaler = pickle.load(scaler_file)

with open(ENCODERS_PATH, "rb") as le_file:
    label_encoders = pickle.load(le_file)
    

# Define the list of categorical and numerical columns
categorical_columns = ["breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"]
numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]

# Define the order of columns as used during training
TRAINING_COLUMNS = ['breed_type', 'pig_type', 'gender', 'age', 'weight', 'temperature', 
                    'heart_rate', 'activity_level', 'symptom_1', 'symptom_2', 'symptom_3', 
                    'duration']
    
# TRAINING_COLUMNS = [
#     "age", "weight", "temperature", "heart_rate", "duration",
#     "breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"
# ]
# # Load the model and scaler once
# with open(MODEL_PATH, "rb") as model_file:
#     clf = pickle.load(model_file)

# with open(SCALER_PATH, "rb") as scaler_file:
#     scaler = pickle.load(scaler_file)
    
# Home / Dashboard View
def home(request):
    
    total_pigs = Pig.objects.count()

    # Total Disease Predictions
    total_predictions = DiseasePrediction.objects.count()

    # Total Health Records
    total_health_records = HealthData.objects.count()

    # Highest Temperature Recorded
    highest_temperature = HealthData.objects.aggregate(Max("temperature"))["temperature__max"]

    # Highest Pulse Recorded
    highest_pulse = HealthData.objects.aggregate(Max("heart_rate"))["heart_rate__max"]

    # Top 5 Pigs with Highest Temperature, Activity Level, and Pulse
    top_pigs_by_temperature = (
    HealthData.objects.select_related("pig")
    .order_by("-temperature")[:5]
    .values("pig__pig_id", "temperature", "activity_level", "heart_rate")
)

    # Top 5 pigs sorted by highest activity level
    top_pigs_by_activity = (
        HealthData.objects.select_related("pig")
        .order_by("-activity_level")[:5]
        .values("pig__pig_id", "temperature", "activity_level", "heart_rate")
    )

    # Top 5 pigs sorted by highest heart rate
    top_pigs_by_heart_rate = (
        HealthData.objects.select_related("pig")
        .order_by("-heart_rate")[:5]
        .values("pig__pig_id", "temperature", "activity_level", "heart_rate")
    )
    # Prepare Response Data
  # Prepare Response Data
    data = {
        "total_pigs": total_pigs,
        "total_predictions": total_predictions,
        "total_health_records": total_health_records,
        "highest_temperature": highest_temperature,
        "highest_pulse": highest_pulse,
        "top_5_pigs_by_temperature": list(top_pigs_by_temperature),
        "top_5_pigs_by_activity": list(top_pigs_by_activity),
        "top_5_pigs_by_heart_rate": list(top_pigs_by_heart_rate),
    }
    return render(request, "index9.html",data)


@swagger_auto_schema(method='get', operation_description="Get API welcome message")
@api_view(['GET'])
@permission_classes([AllowAny])
def home_api(request):
    return JsonResponse({"message": "Welcome to the Pig Health Dashboard API"})

# Predict Disease API
@swagger_auto_schema(
    method='post',
    operation_description="Predict disease based on temperature and heart rate",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        properties={
            'temperature': openapi.Schema(type=openapi.TYPE_NUMBER, description='Body temperature of the pig'),
            'heart_rate': openapi.Schema(type=openapi.TYPE_NUMBER, description='Heart rate of the pig'),
        },
        required=['temperature', 'heart_rate']
    ),
    responses={200: openapi.Response("Disease prediction result")}
)
@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def predict_disease_api(request):
    try:
        data = json.loads(request.body)
        temperature = float(data.get("temperature", 0))
        heart_rate = float(data.get("heart_rate", 0))
        prediction_result = "Fever" if temperature > 39.5 else "Stress" if heart_rate > 150 else "Healthy"
        return JsonResponse({"prediction": prediction_result, "temperature": temperature, "heart_rate": heart_rate}, status=200)
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "Invalid JSON data"}, status=400)

# Post Health Data API
@swagger_auto_schema(
    method='post',
    operation_description="Post pig health data",
    request_body=HealthDataSerializer,
    responses={201: openapi.Response("Health data successfully recorded")}
)



@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def post_health_data_api(request):
    try:
        data = json.loads(request.body)
        serializer = HealthDataSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse({"status": "success", "data": serializer.data}, status=201)
        return JsonResponse({"status": "error", "message": serializer.errors}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "Invalid JSON data"}, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_environmental_data_api(request):
    environmental_data = EnvironmentalData.objects.all()
    serializer = EnvironmentalDataSerializer(environmental_data, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def post_environmental_data_api(request):
    serializer = EnvironmentalDataSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Environmental data posted successfully!"}, status=201)
    return Response(serializer.errors, status=400)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_automated_feeder_data_api(request):
    feeders = AutomatedFeeder.objects.all()
    serializer = AutomatedFeederSerializer(feeders, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def post_automated_feeder_data_api(request):
    serializer = AutomatedFeederSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Automated feeder data posted successfully!"}, status=201)
    return Response(serializer.errors, status=400)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_disease_predictions_api(request):
    predictions = DiseasePrediction.objects.all()
    serializer = DiseasePredictionSerializer(predictions, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def predict_disease_api(request):
    serializer = DiseasePredictionSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Disease prediction created successfully!"}, status=201)
    return Response(serializer.errors, status=400)








def add_pig(request):
    if request.method == "POST":
        pig_id = request.POST.get('pig_id')
        breed_type = request.POST.get('breed_type')
        pig_type = request.POST.get('pig_type')
        age = request.POST.get('age')
        weight = request.POST.get('weight')
        farm_location = request.POST.get('farm_location')

        # Create and save the new Pig object
        new_pig = Pig(
            pig_id=pig_id,
            breed_type=breed_type,
            pig_type=pig_type,
            age=age,
            weight=weight,
            farm_location=farm_location
        )
        new_pig.save()
        pigs = Pig.objects.all()
        breed_choices = Pig.BREED_CHOICES
        pig_type_choices = Pig.PIG_TYPE_CHOICES
        return render(request, 'tables.html', {
            'breed_choices': breed_choices,
            'pig_type_choices': pig_type_choices,
            "pigs": pigs,
        })
 

    else:
        # If not POST, render the modal with the necessary choices
        pigs = Pig.objects.all()
        breed_choices = Pig.BREED_CHOICES
        pig_type_choices = Pig.PIG_TYPE_CHOICES
        return render(request, 'tables.html', {
            'breed_choices': breed_choices,
            'pig_type_choices': pig_type_choices,
            "pigs": pigs,
        })
    return render(request, "tables.html",context)

def prediction_form(request):
    pigs = Pig.objects.all()
    health_data = {hd.pig.pig_id: hd for hd in HealthData.objects.order_by("-recorded_at")}
    predictions = DiseasePrediction.objects.all()
    
    if request.method == "POST":
        try:
            # Extract form data safely
            data = {
                "age": float(request.POST.get("age", 0)),
                "weight": float(request.POST.get("weight", 0)),
                "temperature": float(request.POST.get("temperature", 0)),
                "heart_rate": int(request.POST.get("heart_rate", 0)),
                "duration": float(request.POST.get("duration", 0)),
                "breed_type": request.POST.get("breed_type", ""),
                "pig_type": request.POST.get("pig_type", ""),
                "gender": request.POST.get("gender", ""),
                "activity_level": request.POST.get("activity_level", ""),
                "symptom_1": request.POST.get("symptom_1", ""),
                "symptom_2": request.POST.get("symptom_2", ""),
                "symptom_3": request.POST.get("symptom_3", ""),
            }

           
            test_data = pd.DataFrame([data])

            # Encode categorical columns using the same label encoders used during training
            categorical_columns = ["breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"]
            for col in categorical_columns:
                le = label_encoders.get(col)
                if le:
                    test_data[col] = le.transform([test_data[col][0]])

            # Normalize the numerical columns using the same scaler used during training
            numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]
            test_data[numeric_columns] = scaler.transform(test_data[numeric_columns])

            # Ensure the columns match the training data order
            test_data = test_data[TRAINING_COLUMNS]

            # Make the prediction
            prediction = clf.predict(test_data)[0]
            probability = clf.predict_proba(test_data)[0][1]  # Probability of being "Sick"

            # Save prediction to database
            pig = Pig.objects.get(pig_id=request.POST.get("pig_id"))
            DiseasePrediction.objects.create(
                pig=pig,
                predicted_label="Sick" if prediction == 1 else "Healthy",
                confidence_score=probability
            )

            # Send prediction result as a JSON response
            return JsonResponse({
                "prediction": "Sick" if prediction == 1 else "Healthy",
                "probability": round(probability, 2)
            })
        except ValueError as e:
            return HttpResponse(f"Input Error: {str(e)}", status=400)
        except Exception as e:
            return HttpResponse(f"Error: {str(e)}", status=500)

    return render(request, "prediction.html", {"pigs": pigs, "health_data": health_data, "predictions": predictions})




def prediction_form(request):
    pigs = Pig.objects.all()
    health_data = {hd.pig.pig_id: hd for hd in HealthData.objects.order_by("-recorded_at")}
    predictions = DiseasePrediction.objects.all()
    
    if request.method == "POST":
        try:
            # Extract form data safely
          # Ensure the order matches training columns
            data = {
                "breed_type": request.POST.get("breed_type", ""),
                "pig_type": request.POST.get("pig_type", ""),
                "gender": request.POST.get("gender", ""),
                "age": float(request.POST.get("age", 5)),
                "weight": float(request.POST.get("weight", 0)),
                "temperature": float(request.POST.get("temperature", 0)),
                "heart_rate": int(request.POST.get("heart_rate", 0)),
                "activity_level": request.POST.get("activity_level", ""),
                "symptom_1": request.POST.get("symptom_1", ""),
                "symptom_2": request.POST.get("symptom_2", ""),
                "symptom_3": request.POST.get("symptom_3", ""),
                "duration": float(request.POST.get("duration", 5)),
            }

            
            
        
            
            
            test_data = pd.DataFrame([data])
    
                        # Define categorical and numerical columns
            categorical_columns = ["breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"]

            numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]

            # Encode categorical features using the same label encoders as during training
            for col in categorical_columns:
                le = label_encoders.get(col)
                if le:
                    test_data[col] = le.transform(test_data[col])

            # Scale numerical features using the same scaler as during training
            test_data[numeric_columns] = scaler.transform(test_data[numeric_columns])

            # Ensure the feature order matches the training set
            test_data = test_data[TRAINING_COLUMNS]

            # Make prediction
            prediction = clf.predict(test_data)[0]
            probability = clf.predict_proba(test_data)[0][1]  # Probability of being "Sick"
    
            # Save prediction to database
            
            
            print(request.POST.get("pig_id"))
            pig = Pig.objects.get(pig_id=request.POST.get("pig_id"))
            DiseasePrediction.objects.create(
                pig=pig,
                predicted_label="Sick" if prediction == 1 else "Healthy",
                confidence_score=probability * 100
            )

            # Send prediction result as a JSON response
            return JsonResponse({
                "prediction": "Sick" if prediction == 1 else "Healthy",
                "probability": round(probability * 100, 2)
            })
        except ValueError as e:
            return HttpResponse(f"Input Error: {str(e)}", status=400)
        except Exception as e:
            return HttpResponse(f"Error: {str(e)}", status=500)

    return render(request, "prediction.html", {"pigs": pigs, "health_data": health_data, "predictions": predictions})

def tables(request):
    return render(request, "tables.html")
# Login View
def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("dashboard/")
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})
    return render(request, "login.html")

# Logout View
def logout_view(request):
    logout(request)
    return redirect("login")

# Pig Database View
def pig_database(request):
    pigs = Pig.objects.all()
     # Fetch all pigs from the database

    # Get distinct breed types and pig types
    breed_choices = Pig.BREED_CHOICES  
    pig_type_choices = Pig.PIG_TYPE_CHOICES  

    context = {
        "pigs": pigs,
        "breed_choices": breed_choices,
        "pig_type_choices": pig_type_choices,
    }
    return render(request, "tables.html",context)

# Health Data View
def health_data_view(request):
    if request.method == "POST":
        pig_id = request.POST.get('pig')
        temperature = request.POST.get('temperature')
        heart_rate = request.POST.get('heart_rate')
        respiratory_rate = request.POST.get('respiratory_rate')
        activity_level = request.POST.get('activity_level')
        feeding_behavior = request.POST.get('feeding_behavior')

        # Fetch the selected pig
        pig = Pig.objects.get(id=pig_id)

        # Create and save the new HealthData object
        health_data = HealthData(
            pig=pig,
            temperature=temperature,
            heart_rate=heart_rate,
            respiratory_rate=respiratory_rate,
            activity_level=activity_level,
            feeding_behavior=feeding_behavior
        )
        health_data.save()
        pigs = Pig.objects.all()
        health_data = HealthData.objects.select_related("pig").all()
        return render(request, "healthdata.html", {"health_data": health_data, "pigs": pigs})
          
    pigs = Pig.objects.all()
    health_data = HealthData.objects.select_related("pig").all()
    return render(request, "healthdata.html", {"health_data": health_data, "pigs": pigs})
# View to handle adding health data
def add_health_data(request):
    if request.method == 'POST':
        pig_id = request.POST.get('pig')
        temperature = request.POST.get('temperature')
        heart_rate = request.POST.get('heart_rate')
        respiratory_rate = request.POST.get('respiratory_rate')
        activity_level = request.POST.get('activity_level')
        feeding_behavior = request.POST.get('feeding_behavior')

        pig = Pig.objects.get(id=pig_id)
        HealthData.objects.create(
            pig=pig,
            temperature=temperature,
            heart_rate=heart_rate,
            respiratory_rate=respiratory_rate,
            activity_level=activity_level,
            feeding_behavior=feeding_behavior
        )
        return redirect('health_data_list')  # Redirect to health data list
    
    health_data = HealthData.objects.select_related("pig").all()
    pigs = Pig.objects.all()
    return render(request, "healthdata.html", {"health_data": health_data,'pigs': pigs})
# Dataset View
def dataset_view(request):
    try:
        df = pd.read_csv(DATASET_PATH)  # Load dataset
        data = df.to_dict(orient="records")  # Convert to dictionary for rendering
        return render(request, "dataset_view.html", {"data": data})
    except FileNotFoundError:
        return JsonResponse({"error": "Dataset file not found!"}, status=404)

# Retrain Model View
def retrain_model(request):
    if request.method == "POST":
        try:
            # Load dataset again
            df = pd.read_csv(DATASET_PATH)

            # Process dataset
            df = df.drop(columns=["pig_id"])

            # Encode categorical features
            categorical_columns = ["breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"]
            df_encoded = df.copy()
            for col in categorical_columns:
                df_encoded[col] = df_encoded[col].astype("category").cat.codes

            # Encode target variable
            df_encoded["disease_label"] = df_encoded["disease_label"].map({"Healthy": 0, "Sick": 1})

            # Define features and target
            X = df_encoded.drop(columns=["disease_label"])
            y = df_encoded["disease_label"]

            # Split dataset
            from sklearn.model_selection import train_test_split
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

            # Normalize numerical features
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
            numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]
            X_train[numeric_columns] = scaler.fit_transform(X_train[numeric_columns])
            X_test[numeric_columns] = scaler.transform(X_test[numeric_columns])

            # Train model
            from sklearn.ensemble import RandomForestClassifier
            clf = RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")
            clf.fit(X_train, y_train)

            # Save updated model and scaler
            with open(MODEL_PATH, "wb") as model_file:
                pickle.dump(clf, model_file)

            with open(SCALER_PATH, "wb") as scaler_file:
                pickle.dump(scaler, scaler_file)

            return JsonResponse({"message": "Model retrained successfully!"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return render(request, "retrain_model.html")

# Prediction View
@csrf_exempt
def predict_disease(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # Convert input data to DataFrame
            df_input = pd.DataFrame([data])

            # Preprocess numerical features
            numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]
            df_input[numeric_columns] = scaler.transform(df_input[numeric_columns])

            # Make prediction
            prediction = model.predict(df_input)

            # Convert prediction to a readable format
            result = "Healthy" if prediction[0] == 0 else "Sick"

            return JsonResponse({"prediction": result})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"message": "Send a POST request with JSON data."}, status=400)
