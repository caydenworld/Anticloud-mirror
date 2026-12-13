from engine import *
from flask import Flask

app = Flask(__name__)


@app.route("/")
def hello_world():
    return os.path.dirname(os.path.dirname(__file__)) + "/frontend/dist/index.html"


@app.route("/scan")
def api_scan():
    scan_files(Path.home())
    return "<p>Scanned.</p>"


def run_server():
    app.run()
