
import base64
import streamlit as st
from groq import Groq

st.title("Random Image Classifier")

Key = st.sidebar.text_input(
    "Enter your Groq API key",
    type="password"
)

img = st.file_uploader(
    "Upload an image",
    type=["jpg", "jpeg", "png"]
)

if img and Key:

    st.image(img, width=200)

    url = f"data:{img.type};base64,{base64.b64encode(img.getvalue()).decode('utf-8')}"

    if st.button("Classify Image"):

        try:
            client = Groq(api_key=Key)

            r = client.chat.completions.create(
                model="qwen/qwen3.8-27b",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "What is inside this image? Name it in 3 lines."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": url
                                }
                            }
                        ]
                    }
                ],
                max_completion_tokens=200
            )

            st.success("AI Prediction:")
            st.write(r.choices[0].message.content)

        except Exception as e:
            st.error(f"Error: {e}")

elif not Key:
    st.info("Please enter your Groq API key.")


