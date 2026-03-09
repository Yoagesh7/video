"""
Helper script – creates a sample PDF with AI / ML content for testing
the Mini RAG pipeline.

Usage:
    python create_sample_pdf.py
"""

import fitz  # PyMuPDF


def create_sample_pdf(output_path: str = "sample.pdf"):
    """Generate a multi-page PDF with sample educational content."""

    pages = [
        # Page 1 – Introduction
        (
            "Introduction to Artificial Intelligence",
            (
                "Artificial intelligence (AI) is the simulation of human intelligence "
                "processes by computer systems. These processes include learning, "
                "reasoning, and self-correction. AI has become one of the most "
                "transformative technologies of the 21st century.\n\n"
                "The field of AI research was founded at a workshop held on the campus "
                "of Dartmouth College during the summer of 1956. The attendees became "
                "the leaders of AI research for decades. Many of them predicted that "
                "machines would be capable of doing any work a human could within a "
                "generation. Today we see AI everywhere, from virtual assistants to "
                "self-driving cars."
            ),
        ),
        # Page 2 – Machine Learning
        (
            "Machine Learning Fundamentals",
            (
                "Machine learning is a subset of artificial intelligence that focuses "
                "on building systems that learn from data. Unlike traditional programming "
                "where rules are explicitly coded, machine learning algorithms use "
                "statistical methods to find patterns in data.\n\n"
                "Supervised learning uses labelled data to train models. The algorithm "
                "learns a mapping from inputs to outputs by studying example pairs. "
                "Common supervised learning tasks include classification and regression.\n\n"
                "Unsupervised learning discovers hidden patterns in unlabelled data. "
                "Clustering, dimensionality reduction, and anomaly detection are typical "
                "unsupervised learning applications."
            ),
        ),
        # Page 3 – Neural Networks
        (
            "Neural Networks and Deep Learning",
            (
                "Neural networks are computing systems inspired by biological neural "
                "networks in the human brain. They consist of layers of interconnected "
                "nodes (neurons) that process information using connectionist approaches.\n\n"
                "Deep learning refers to neural networks with multiple hidden layers. "
                "Convolutional neural networks (CNNs) excel at image recognition tasks, "
                "while recurrent neural networks (RNNs) are designed for sequential data "
                "such as text and speech.\n\n"
                "Transformers have revolutionised natural language processing. Models "
                "like BERT and GPT use self-attention mechanisms to understand context "
                "and generate human-like text. These models are trained on massive "
                "datasets and have billions of parameters."
            ),
        ),
        # Page 4 – Applications
        (
            "Real-World Applications of AI",
            (
                "AI applications span virtually every industry. In healthcare, machine "
                "learning models assist with diagnosis, drug discovery, and personalised "
                "treatment plans. In finance, algorithms detect fraud and optimise "
                "trading strategies.\n\n"
                "Natural language processing powers virtual assistants, chatbots, and "
                "translation services. Computer vision enables facial recognition, "
                "autonomous vehicles, and quality control in manufacturing.\n\n"
                "Retrieval-Augmented Generation (RAG) is an exciting technique that "
                "combines information retrieval with text generation. RAG systems first "
                "search a knowledge base for relevant documents, then use those documents "
                "as context to generate accurate and grounded responses. This approach "
                "reduces hallucination and keeps answers factual."
            ),
        ),
        # Page 5 – Future
        (
            "The Future of AI",
            (
                "The future of AI holds tremendous promise. Researchers are working on "
                "artificial general intelligence (AGI) that could match human cognitive "
                "abilities across all domains. Ethical AI development focuses on fairness, "
                "transparency, and accountability.\n\n"
                "Edge AI brings intelligence to devices like smartphones and IoT sensors, "
                "enabling real-time processing without cloud connectivity. Federated "
                "learning allows models to be trained across decentralised data sources "
                "while preserving privacy.\n\n"
                "As AI continues to evolve, collaboration between humans and machines will "
                "redefine productivity, creativity, and problem-solving across society."
            ),
        ),
    ]

    doc = fitz.open()  # new empty PDF

    for title, body in pages:
        page = doc.new_page(width=612, height=792)  # US Letter size

        # Title
        title_rect = fitz.Rect(50, 50, 562, 100)
        page.insert_textbox(
            title_rect,
            title,
            fontsize=18,
            fontname="helv",
            color=(0.1, 0.2, 0.5),
        )

        # Body text
        body_rect = fitz.Rect(50, 110, 562, 742)
        page.insert_textbox(
            body_rect,
            body,
            fontsize=12,
            fontname="helv",
            color=(0.1, 0.1, 0.1),
        )

    doc.save(output_path)
    doc.close()
    print(f"Sample PDF created: {output_path}  ({len(pages)} pages)")


if __name__ == "__main__":
    create_sample_pdf()
