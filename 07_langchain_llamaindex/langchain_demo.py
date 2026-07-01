"""
CHUNK 07 — LangChain + LlamaIndex
====================================
Covers:
- LangChain chains and prompts
- LangChain memory (conversation history)
- LangChain agents with tools
- LlamaIndex document indexing
- LlamaIndex query engine
- Combining both frameworks
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ══════════════════════════════════════════
# LANGCHAIN SECTION
# ══════════════════════════════════════════
try:
    from langchain_anthropic import ChatAnthropic
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.messages import HumanMessage, AIMessage
    from langchain.chains import ConversationChain
    from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
    from langchain.tools import Tool
    from langchain.agents import initialize_agent, AgentType

    # ── Setup LLM ────────────────────────────────────────────
    llm = ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        max_tokens=1024
    )

    # ── 1. Simple Chain ───────────────────────────────────────
    def simple_chain_demo():
        print("=== SIMPLE CHAIN ===")
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a {role}. Answer in {language}."),
            ("human", "{question}")
        ])
        chain  = prompt | llm
        result = chain.invoke({
            "role":     "Python expert",
            "language": "English",
            "question": "What is a decorator in Python?"
        })
        print(result.content)

    # ── 2. Conversation with Memory ───────────────────────────
    def memory_chain_demo():
        print("\n=== CONVERSATION WITH MEMORY ===")
        memory = ConversationBufferMemory(return_messages=True)
        chain  = ConversationChain(llm=llm, memory=memory, verbose=False)

        print(chain.predict(input="My name is Ahmed and I love Python."))
        print(chain.predict(input="What is my name and what do I love?"))
        # Memory retains context between turns

    # ── 3. Agent with Tools ───────────────────────────────────
    def agent_demo():
        print("\n=== AGENT WITH TOOLS ===")

        def calculate(expression: str) -> str:
            try:
                return str(eval(expression))
            except Exception as e:
                return f"Error: {e}"

        def get_word_count(text: str) -> str:
            return f"Word count: {len(text.split())}"

        tools = [
            Tool(name="Calculator",
                 func=calculate,
                 description="Useful for math calculations. Input: math expression"),
            Tool(name="WordCounter",
                 func=get_word_count,
                 description="Counts words in text. Input: text string"),
        ]

        agent = initialize_agent(
            tools=tools,
            llm=llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True
        )
        result = agent.run("What is 25 * 48? Then count the words in 'Hello world this is a test'")
        print(result)

    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"LangChain not installed: {e}")
    print("Run: pip install langchain langchain-anthropic")
    LANGCHAIN_AVAILABLE = False


# ══════════════════════════════════════════
# LLAMAINDEX SECTION
# ══════════════════════════════════════════
try:
    from llama_index.core import VectorStoreIndex, Document, Settings
    from llama_index.llms.anthropic import Anthropic as LlamaAnthropic
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.core.query_engine import RetrieverQueryEngine

    def llamaindex_demo():
        print("\n=== LLAMAINDEX RAG ===")

        # Configure LLM
        Settings.llm = LlamaAnthropic(
            model="claude-sonnet-4-6",
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )

        # Create documents
        documents = [
            Document(text="""
                JWT (JSON Web Token) is used for authentication.
                It contains header, payload, and signature parts.
                Access tokens expire in 1 hour. Refresh tokens in 30 days.
            """, metadata={"source": "jwt_docs"}),
            Document(text="""
                RAG (Retrieval Augmented Generation) retrieves relevant documents
                before generating an answer. It reduces hallucinations.
                Vector databases store embeddings for semantic search.
            """, metadata={"source": "rag_docs"}),
        ]

        # Build index
        splitter = SentenceSplitter(chunk_size=256, chunk_overlap=20)
        index    = VectorStoreIndex.from_documents(documents, transformations=[splitter])

        # Query
        query_engine = index.as_query_engine()
        response = query_engine.query("What is JWT and how long do tokens last?")
        print(f"Answer: {response}")

    LLAMAINDEX_AVAILABLE = True
except ImportError as e:
    print(f"LlamaIndex not installed: {e}")
    print("Run: pip install llama-index llama-index-llms-anthropic")
    LLAMAINDEX_AVAILABLE = False


# ── Demo Runner ───────────────────────────────────────────────
if __name__ == "__main__":
    if LANGCHAIN_AVAILABLE:
        simple_chain_demo()
        memory_chain_demo()
        # agent_demo()  # Uncomment to test agent

    if LLAMAINDEX_AVAILABLE:
        llamaindex_demo()
