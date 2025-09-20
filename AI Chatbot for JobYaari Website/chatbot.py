import os
import streamlit as st
from dotenv import load_dotenv
from langchain.document_loaders.csv_loader import CSVLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.llms import OpenAI

# Load API Key
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# 1. Load the knowledge base
loader = CSVLoader(file_path='jobyaari_knowledge_base.csv', encoding="utf-8", csv_args={'delimiter': ','})
data = loader.load()

# 2. Create Embeddings and Vector Store
# This turns your text data into numerical vectors for searching
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(data, embeddings)

# 3. Create the Chatbot Chain (RetrievalQA)
# This chain links the Language Model with your data retriever
llm = OpenAI(temperature=0)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(),
    return_source_documents=True
)

# --- Streamlit UI for the Chatbot ---
st.title("JobYaari AI Assistant 🤖")
st.write("Ask me about job notifications in Engineering, Science, Commerce, and Education!")

user_query = st.text_input("Your question:")

if user_query:
    with st.spinner("Searching for jobs..."):
        # 4. Run the query through the chain
        result = qa_chain({"query": user_query})
        
        st.subheader("Answer:")
        st.write(result["result"])
        
        # Optionally display the source data it used to answer
        with st.expander("Show sources"):
            st.write(result["source_documents"])