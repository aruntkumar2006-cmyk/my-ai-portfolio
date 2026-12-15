
import streamlit as st
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier

# App title
st.title("Handwritten Digit Recognition Detector")

# Load dataset
X, y = load_digits(return_X_y=True)

# Train model
model = MLPClassifier(max_iter=1000, random_state=42)
model.fit(X[:1500], y[:1500])

# Display accuracy
accuracy = model.score(X[1500:], y[1500:])
st.metric("Accuracy", f"{accuracy * 100:.0f}%")

# Select digit
i = st.slider("Select a digit to test", 1500, len(X) - 1)

# Display image
st.image(
    X[i].reshape(8, 8) / 16,
    width=200,
    clamp=True
)

# Predict digit
prediction = model.predict(X[i].reshape(1, -1))[0]

# Display result
st.success(f"AI says: {prediction} | Actual: {y[i]}")

