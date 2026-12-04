from flask import Flask, jsonify, request


def create_app():
    app = Flask(__name__)
    # In-memory storage. A fresh app instance starts with no tasks,
    # which keeps every test independent of the others.
    app.config["TASKS"] = {}
    app.config["NEXT_ID"] = 1

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.get("/tasks")
    def list_tasks():
        tasks = list(app.config["TASKS"].values())
        return jsonify(tasks), 200

    @app.post("/tasks")
    def create_task():
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "title is required"}), 400

        task_id = app.config["NEXT_ID"]
        app.config["NEXT_ID"] = task_id + 1
        task = {"id": task_id, "title": title.strip(), "done": False}
        app.config["TASKS"][task_id] = task
        return jsonify(task), 201

    @app.get("/tasks/<int:task_id>")
    def get_task(task_id):
        task = app.config["TASKS"].get(task_id)
        if task is None:
            return jsonify({"error": "task not found"}), 404
        return jsonify(task), 200

    @app.post("/tasks/<int:task_id>/complete")
    def complete_task(task_id):
        task = app.config["TASKS"].get(task_id)
        if task is None:
            return jsonify({"error": "task not found"}), 404
        task["done"] = True
        return jsonify(task), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
