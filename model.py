import joblib
from sklearn.tree import DecisionTreeClassifier

# Training data
# [fever, appetite]
X = [
    [1, 1],
    [1, 0],
    [0, 1],
    [0, 0]
]

y = [
    "Foot and Mouth Disease",
    "Lumpy Skin Disease",
    "Skin Infection",
    "Healthy"
]

model = DecisionTreeClassifier()
model.fit(X, y)

joblib.dump(model, "model.pkl")

print("✅ model.pkl recreated successfully")
