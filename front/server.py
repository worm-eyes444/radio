
import os
from flask import Flask, render_template

server = Flask(__name__)

channels = ['default', '1']



@server.route("/radio")
@server.route("/radio/<channel>")
def radio():
    return render_template('index.html', channel=channel)


if __name__ == '__main__':
    app.run(debug=True)

