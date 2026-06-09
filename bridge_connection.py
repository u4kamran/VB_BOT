from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/test')
def test():
    return jsonify({
        "status": "ok",
        "message": "Bridge working"
    })

if __name__ == '__main__':
    app.run(port=5000)