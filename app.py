from flask import Flask, request, jsonify, render_template
from threading import Thread
from queue_worker import roll_queue, worker, processed_rolls, queued_rolls

app = Flask(__name__)

# Start background worker
Thread(target=worker, daemon=True).start()


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/submit", methods=["POST"])
def submit_roll():
    data = request.json
    roll = data.get("roll")

    if not roll:
        return jsonify({"error": "roll number required"}), 400

    # Already processed
    if roll in processed_rolls:
        return jsonify({
            "message": "Roll number already processed",
            "roll": roll
        }), 200

    # Already in queue
    if roll in queued_rolls:
        return jsonify({
            "message": "Roll number already in queue",
            "roll": roll
        }), 200

    # Add to queue
    roll_queue.put(roll)
    queued_rolls.add(roll)

    return jsonify({
        "message": "Roll number added to queue",
        "roll": roll
    }), 202


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=True)
