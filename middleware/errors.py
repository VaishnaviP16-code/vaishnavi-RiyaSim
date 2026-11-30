import logging
from flask import render_template


def register_error_handlers(app):
    handler = logging.FileHandler("app.log")
    handler.setLevel(logging.WARNING)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    app.logger.addHandler(handler)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="Page not found"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("error.html", code=500, message="Something went wrong. Please try again later."), 500