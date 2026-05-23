import os
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def room():
    # Simple endpoint to serve the beautiful TryHackMe style room dashboard
    return render_template('room.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
