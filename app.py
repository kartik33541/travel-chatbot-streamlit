# import streamlit as st
# import os
# from dotenv import load_dotenv
# import glob
# from openai import OpenAI

# # Load env
# load_dotenv()

# azure_openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
# api_key = os.getenv("API_KEY")
# model_deployment = os.getenv("MODEL_DEPLOYMENT")

# # Initialize client
# client = OpenAI(
#     base_url=azure_openai_endpoint,
#     api_key=api_key
# )

# st.title("🌍 Travel Chatbot (RAG + Web Search)")

# # Session state
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# if "vector_store_id" not in st.session_state:
#     # Create vector store ONCE
#     vector_store = client.vector_stores.create(name="travel-brochures")

#     file_streams = [open(f, "rb") for f in glob.glob("brochures/*.pdf")]

#     if file_streams:
#         file_batch = client.vector_stores.file_batches.upload_and_poll(
#             vector_store_id=vector_store.id,
#             files=file_streams
#         )

#         for f in file_streams:
#             f.close()

#         st.session_state.vector_store_id = vector_store.id
#     else:
#         st.error("No PDF files found in brochures folder!")

# # Display chat history
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # User input
# user_input = st.chat_input("Ask your travel question...")

# if user_input:
#     # Show user message
#     st.session_state.messages.append({"role": "user", "content": user_input})
#     with st.chat_message("user"):
#         st.markdown(user_input)

#     # Get response
#     response = client.responses.create(
#         model=model_deployment,
#         instructions="""
#         You are a travel assistant.
#         Use file_search for brochure data.
#         Use web_search for latest info.
#         """,
#         input=user_input,
#         tools=[
#             {
#                 "type": "file_search",
#                 "vector_store_ids": [st.session_state.vector_store_id]
#             },
#             {
#                 "type": "web_search_preview"
#             }
#         ]
#     )

#     reply = response.output_text

#     # Show assistant message
#     st.session_state.messages.append({"role": "assistant", "content": reply})
#     with st.chat_message("assistant"):
#         st.markdown(reply)





import streamlit as st
import glob
from openai import OpenAI

# Load secrets (Streamlit Cloud)
azure_openai_endpoint = st.secrets["AZURE_OPENAI_ENDPOINT"]
api_key = st.secrets["API_KEY"]
model_deployment = st.secrets["MODEL_DEPLOYMENT"]

# Initialize client
client = OpenAI(
    base_url=azure_openai_endpoint,
    api_key=api_key
)

st.title("🌍 Travel Chatbot (RAG + Web Search)")

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "vector_store_id" not in st.session_state:
    with st.spinner("Setting up knowledge base..."):
        vector_store = client.vector_stores.create(name="travel-brochures")

        file_streams = [open(f, "rb") for f in glob.glob("brochures/*.pdf")]

        if file_streams:
            file_batch = client.vector_stores.file_batches.upload_and_poll(
                vector_store_id=vector_store.id,
                files=file_streams
            )

            for f in file_streams:
                f.close()

            st.session_state.vector_store_id = vector_store.id
        else:
            st.error("No PDF files found in brochures folder!")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
user_input = st.chat_input("Ask your travel question...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.spinner("Thinking..."):
        try:
            response = client.responses.create(
                model=model_deployment,
                instructions="""
                You are a travel assistant.
                Use file_search for brochure data.
                Use web_search for latest info.
                """,
                input=user_input,
                tools=[
                    {
                        "type": "file_search",
                        "vector_store_ids": [st.session_state.vector_store_id]
                    },
                    {
                        "type": "web_search_preview"
                    }
                ]
            )

            reply = response.output_text

        except Exception as e:
            reply = f"Error: {str(e)}"

    st.session_state.messages.append({"role": "assistant", "content": reply})

    with st.chat_message("assistant"):
        st.markdown(reply)