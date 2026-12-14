from matplotlib.pylab import logistic
import pandas as pd
import numpy as np


# 1. FILE PATH


file_path = r"C:\Users\Harsha C B\Downloads\archive\Criteo_1M_with_nans.csv"

# 2. LOAD A SMALL SAMPLE FOR UNDERSTANDING THE DATA


df = pd.read_csv(file_path, nrows=10000)

print("Shape:", df.shape)
print("\nColumns:")
print(df.columns)

print("\nFirst 5 rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nUnique values:")
print(df.nunique())


# 3. IDENTIFY TARGET + FEATURE COLUMNS


target = "target"

X = df.drop(columns=[target])
y = df[target]

print("\nFeatures:")
print(X.columns)

print("\nTarget distribution:")
print(y.value_counts())



# 4. IDENTIFY NUMERICAL AND CATEGORICAL COLUMNS


num_cols = X.select_dtypes(include=np.number).columns.tolist()
cat_cols = X.select_dtypes(include=["object"]).columns.tolist()

print("\nNumerical columns:")
print(num_cols)

print("\nCategorical columns:")
print(cat_cols)



# 5. MISSING VALUES


missing_count = df.isnull().sum()

missing_percentage = (missing_count / len(df)) * 100

missing_report = pd.DataFrame({
    "missing_count": missing_count,
    "missing_percentage": missing_percentage
})

print("\nMissing-value report:")
print(missing_report.sort_values(
    "missing_percentage",
    ascending=False
))


# 6. REMOVE COLUMNS WITH EXTREMELY HIGH MISSING VALUES


# Example threshold: > 70% missing
high_missing_cols = missing_report[
    missing_report["missing_percentage"] > 70
].index.tolist()

print("\nColumns with >70% missing:")
print(high_missing_cols)

# Remove them
df = df.drop(columns=high_missing_cols)



# 7. UPDATE NUMERICAL / CATEGORICAL COLUMNS


num_cols = df.select_dtypes(include=np.number).columns.tolist()
cat_cols = df.select_dtypes(include=["object"]).columns.tolist()

# Don't include target as a feature
if target in num_cols:
    num_cols.remove(target)

if target in cat_cols:
    cat_cols.remove(target)



# 8. HANDLE MISSING NUMERICAL VALUES


for col in num_cols:
    df[col] = df[col].fillna(df[col].median())



# 9. HANDLE MISSING CATEGORICAL VALUES


for col in cat_cols:
    df[col] = df[col].fillna("Unknown")



# 10. REMOVE DUPLICATES


print("\nDuplicates before:", df.duplicated().sum())

df = df.drop_duplicates()

print("Duplicates after:", df.duplicated().sum())


# 11. CHECK NUMERICAL STATISTICS


print("\nNumerical statistics:")
print(df[num_cols].describe())

# 12. OUTLIER DETECTION USING IQR


for col in num_cols:

    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)

    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = ((df[col] < lower) | (df[col] > upper)).sum()

    print(col, "→ outliers:", outliers)



# 13. CHECK CATEGORICAL VALUES


for col in cat_cols:
    print("\n", col)
    print(df[col].value_counts().head(10))


# 14. CONVERT CATEGORICAL COLUMNS TO CATEGORY TYPE


for col in cat_cols:
    df[col] = df[col].astype("category")



# 15. FINAL CHECK


print("\nFinal shape:", df.shape)

print("\nFinal missing values:")
print(df.isnull().sum())

print("\nFinal data types:")
print(df.dtypes)

print("\nFinal sample:")
print(df.head())

# ML block starts here to split the data into train and test sets, and then train a model.
#Splitting the data into train and test sets

from sklearn.model_selection import train_test_split
X_train,X_test,Y_train,Y_test = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
print(X_train)
print(X_test)
print(Y_train)
print(Y_test)

#identify the categorical and numerical columns in the training set
num_cols=X_train.select_dtypes(include=np.number).columns.tolist()
cat_cols=X_train.select_dtypes(include=["object"]).columns.tolist()
print("Numerical columns:",num_cols)
print("Categorical columns:",cat_cols)

#create the preprocessor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("num", num_pipeline, num_cols),
    ("cat", cat_pipeline, cat_cols)
])
X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)

#Training the first ml model

from sklearn.linear_model import LogisticRegression
model=LogisticRegression(max_iter=1000)
model.fit(X_train_processed,Y_train)
Y_pred=model.predict(X_test_processed)

#Evaluating the model
from sklearn.metrics import accuracy_score,recall_score,precision_score,f1_score,confusion_matrix
accuracy=accuracy_score(Y_test,Y_pred)
recall=recall_score(Y_test,Y_pred)
precision=precision_score(Y_test,Y_pred)
f1=f1_score(Y_test,Y_pred)
cm=confusion_matrix(Y_test,Y_pred)
print("Accuracy of the model:",accuracy)
print("Recall of the model:",recall)
print("Precision of the model:",precision)
print("F1-score of the model:",f1)
print("Confusion Matrix of the model:",cm)

print(Y_train.value_counts())
print(Y_train.value_counts(normalize=True))
from sklearn.linear_model import LogisticRegression
model = LogisticRegression(max_iter=1000, class_weight='balanced')
model.fit(X_train_processed, Y_train)
y_pred = model.predict(X_test_processed)
from sklearn.metrics import classification_report, confusion_matrix
print(classification_report(Y_test, y_pred))
print(confusion_matrix(Y_test, y_pred))

#Random forest classifier
from sklearn.ensemble import  RandomForestClassifier
rf_model=RandomForestClassifier(n_estimators=100,random_state=42,class_weight='balanced')
rf_model.fit(X_train_processed, Y_train)
y_pred_rf=rf_model.predict(X_test_processed)
probs=rf_model.predict_proba(X_test_processed)

#Evaluating the random forest model
from sklearn.metrics import classification_report, confusion_matrix,accuracy_score
print("accuracy of random forest model",accuracy_score(Y_test,y_pred_rf))
print("classification report of random forest model",classification_report(Y_test,y_pred_rf))
print("confusion matrix of random forest model",confusion_matrix(Y_test,y_pred_rf))

print(probs.shape)
class_1_probs=probs[:,1]
print(class_1_probs)
Y_pred_threshold=(class_1_probs>=0.28).astype(int)
print("Predictions with threshold:", Y_pred_threshold)
print("Classification report with threshold:", classification_report(Y_test, Y_pred_threshold))
print("Confusion matrix with threshold:", confusion_matrix(Y_test, Y_pred_threshold))

#xgboost classifier
from xgboost import XGBClassifier
scale_pos_weight = (Y_train==0).sum() / (Y_train==1).sum()
print("Scale pos weight:", scale_pos_weight)
xgb_model=XGBClassifier(n_estimators=100,random_state=42,eval_metric="logloss",scale_pos_weight=scale_pos_weight)
xgb_model.fit(X_train_processed,Y_train)
y_pred_xgb=xgb_model.predict(X_test_processed)

from sklearn.metrics import classification_report,confusion_matrix,accuracy_score
print("Accuracy of XGBoost model:", accuracy_score(Y_test, y_pred_xgb))
print("Classification report of XGBoost model:", classification_report(Y_test, y_pred_xgb))
print("Confusion matrix of XGBoost model:", confusion_matrix(Y_test, y_pred_xgb))
scale_pos_weight = (Y_train==0).sum() / (Y_train==1).sum()
print("Scale pos weight:", scale_pos_weight)

from sklearn.metrics import classification_report,confusion_matrix,accuracy_score
print("Accuracy of XGBoost model:", accuracy_score(Y_test, y_pred_xgb))
print("Classification report of XGBoost model:", classification_report(Y_test, y_pred_xgb))
print("Confusion matrix of XGBoost model:", confusion_matrix(Y_test, y_pred_xgb))


