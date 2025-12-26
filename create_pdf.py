from reportlab.pdfgen import canvas

def create_dummy_pdf(filename):
    c = canvas.Canvas(filename)
    c.drawString(100, 750, "Knowledge Assistant Test Document")
    c.drawString(100, 730, "This is a sample sentence to test the RAG system.")
    c.drawString(100, 710, "The capital of France is Paris.")
    c.drawString(100, 690, "Machine Learning is fascinating.")
    c.save()

if __name__ == "__main__":
    create_dummy_pdf("test_doc.pdf")
