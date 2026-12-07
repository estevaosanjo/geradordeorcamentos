from flask import Flask, render_template
from routes.orcamentopdf import pdf_bp
from livereload import Server

app = Flask(__name__)

app.register_blueprint(pdf_bp)

@app.route("/")
def inicio():
    return render_template("index.html")

if __name__ == "__main__":
    server = Server(app.wsgi_app)
    server.watch("templates/")
    server.watch("static/css/")
    server.watch("static/js/")
    server.serve(port=5000)



