import streamlit as st
import os
from dotenv import load_dotenv

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import AzureChatOpenAI
from langchain_community.retrievers import AzureAISearchRetriever

load_dotenv()

st.title("ChatBot")

os.environ["AZURE_AI_SEARCH_SERVICE_NAME"] = os.getenv("AZURE_AI_SEARCH_SERVICE_NAME")
os.environ["AZURE_AI_SEARCH_INDEX_NAME"] = os.getenv("AZURE_AI_SEARCH_INDEX_NAME")
os.environ["AZURE_AI_SEARCH_API_KEY"] = os.getenv("AZURE_AI_SEARCH_API_KEY")

retriever = AzureAISearchRetriever(
    content_key= "Answer",
    top_k=3,
    index_name=os.getenv("AZURE_AI_SEARCH_INDEX_NAME")
)

prompt = ChatPromptTemplate.from_template(
    """
    Answer the question based only on the context provided.
    Context: {context}
    Question: {question}
    """
)

llm = AzureChatOpenAI(
    deployment_name="gpt-35-turbo",
    api_version="2025-01-01-preview",
    azure_endpoint=os.getenv("AZURE_END_POINT_URL"),
    api_key=os.getenv("AZURE_OPEN_AI_API_KEY"),
    model="gpt-35-turbo"

)

chain = (
    {"context": retriever, "question":RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

if "openai_model" not in st.session_state:
    st.session_state["openai_model"] = "gpt-35-turbo"

if "messages" not in st.session_state:
    st.session_state.messages=[]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_question := st.chat_input("How Can I help you?"):
    st.session_state.messages.append({"role":"user", "content": user_question})

    with st.chat_message("user"):
        st.markdown(user_question)
    with st.chat_message("assistant"):
        response = chain.invoke(user_question)
        st.write(response)
        st.session_state.messages.append({"role":"assistant", "content": response})