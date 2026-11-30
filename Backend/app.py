import os
import sqlite3
import stripe


from flask import (
    Flask,
    request,
    jsonify,
    session,
    send_from_directory
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)

app.secret_key = os.environ["FLASK_SECRET_KEY"]
stripe.api_key = os.environ["STRIPE_SECRET_KEY"]

DIAMOND_PACKAGES = {
    "starter": {
        "diamonds": 100,
        "price": 99
    },
    "standard": {
        "diamonds": 550,
        "price": 499
    },
    "premium": {
        "diamonds": 1200,
        "price": 999
    },
    "ultimate": {
        "diamonds": 2500,
        "price": 1999
    }
}

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DATABASE = os.path.join(
    os.path.dirname(__file__), "tagteam.db"
)

WEBSITE = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "Tag Team Website"
    )
)



def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                gold INTEGER NOT NULL DEFAULT 0,
                premium_currency INTEGER NOT NULL DEFAULT 0
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                stripe_session_id TEXT NOT NULL UNIQUE,
                diamonds INTEGER NOT NULL,
                amount_paid INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)



@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}

    username = str(data.get("username", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if (
        not username
        or not email
        or not isinstance(password, str)
        or len(password) < 8
    ):
        return jsonify({
            "error": "Enter a username, email, and password of at least 8 characters."
        }), 400

    password_hash = generate_password_hash(password)

    try:
        with get_db() as db:
            db.execute("""
                INSERT INTO users
                (username, email, password_hash)
                VALUES (?, ?, ?)
            """, (username, email, password_hash))

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Username or email already exists."
        }), 409

    return jsonify({
        "message": "Account created successfully!"
    }), 201



@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not email or not isinstance(password, str):
        return jsonify({
            "error": "Invalid email or password."
        }), 400

    with get_db() as db:
        user = db.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

    if user is None or not check_password_hash(
        user["password_hash"], password
    ):
        return jsonify({
            "error": "Invalid email or password."
        }), 401

    session.clear()
    session["user_id"] = user["id"]

    return jsonify({
        "message": "Login successful!",
        "username": user["username"]
    }), 200



@app.get("/api/me")
def current_player():
    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "error": "Not logged in."
        }), 401

    with get_db() as db:
        user = db.execute("""
            SELECT id, username, email,
                   gold, premium_currency
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    if user is None:
        session.clear()
        return jsonify({
            "error": "Account not found."
        }), 401

    return jsonify(dict(user)), 200



@app.post("/api/logout")
def logout():
    session.clear()

    return jsonify({
        "message": "Logged out successfully!"
    }), 200

@app.post("/api/create-checkout-session")
def create_checkout_session():
    user_id = session.get("user_id")

    if user_id is None:
        return jsonify({
            "error": "You must be logged in."
        }), 401

    data = request.get_json(silent=True) or {}
    package_id = data.get("package")

    if not isinstance(package_id, str):
        return jsonify({"error": "Invalid package."}), 400

    package = DIAMOND_PACKAGES.get(package_id)

    if package is None:
        return jsonify({
            "error": "Invalid diamond package."
        }), 400

    with get_db() as db:
        user = db.execute("""
            SELECT id, email FROM users WHERE id = ?
        """, (user_id,)).fetchone()

    if user is None:
        return jsonify({
            "error": "Account not found."
        }), 401

    base_url = os.environ.get(
        "TAGTEAM_BASE_URL",
        "http://127.0.0.1:5000"
    ).rstrip("/")

    try:
        checkout = stripe.checkout.Session.create(
            allowed_payment_method_types=["card"],
            mode="payment",

            customer_email=user["email"],

            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": (
                                f'{package["diamonds"]} '
                                'TagTeam Diamonds'
                            )
                        },
                        "unit_amount": package["price"]
                    },
                    "quantity": 1
                }
            ],

            metadata={
                "user_id": str(user_id),
                "package_id": package_id
            },

            success_url=(
                base_url + "/shop.html?payment=success"
            ),

            cancel_url=(
                base_url + "/shop.html?payment=cancelled"
            )
        )

        return jsonify({
            "url": checkout.url
        }), 200

    except stripe.StripeError:
        app.logger.exception("Stripe checkout failed")

        return jsonify({
            "error": "Unable to start checkout."
        }), 502

@app.post("/api/stripe-webhook")
def stripe_webhook():

    webhook_secret = os.environ.get(
        "STRIPE_WEBHOOK_SECRET"
    )

    if not webhook_secret:
        return jsonify({
            "error": "Webhook not configured."
        }), 503

    payload = request.get_data()

    signature = request.headers.get(
        "Stripe-Signature", ""
    )

    try:
        event = stripe.Webhook.construct_event(
            payload,
            signature,
            webhook_secret
        )

    except (ValueError, stripe.SignatureVerificationError) as e:
        app.logger.error("Webhook verification failed: %s", e)
        return jsonify({"error": "Invalid webhook."}), 400

    if event["type"] == "checkout.session.completed":

        checkout = event["data"]["object"].to_dict()

        if checkout["payment_status"] != "paid":
            return jsonify({"received": True}), 200

        if checkout["mode"] != "payment":
            return jsonify({"received": True}), 200

        metadata = checkout.get("metadata") or {}

        package_id = metadata.get("package_id")
        package = DIAMOND_PACKAGES.get(package_id)

        try:
            user_id = int(metadata["user_id"])
        except (KeyError, ValueError, TypeError):
            return jsonify({
                "error": "Invalid player."
            }), 400

        if package is None:
            return jsonify({
                "error": "Invalid package."
            }), 400

        if (
            checkout["amount_total"] != package["price"]
            or checkout["currency"] != "usd"
        ):
            return jsonify({
                "error": "Payment amount mismatch."
            }), 400

        session_id = checkout["id"]

        try:
            with get_db() as db:

                db.execute("BEGIN IMMEDIATE")

                existing = db.execute("""
                    SELECT id FROM purchases
                    WHERE stripe_session_id = ?
                """, (session_id,)).fetchone()

                if existing:
                    return jsonify({
                        "received": True
                    }), 200

                updated = db.execute("""
                    UPDATE users
                    SET premium_currency =
                        premium_currency + ?
                    WHERE id = ?
                """, (
                    package["diamonds"],
                    user_id
                ))

                if updated.rowcount != 1:
                    return jsonify({
                        "error": "Account not found."
                    }), 400

                db.execute("""
                    INSERT INTO purchases (
                        user_id,
                        stripe_session_id,
                        diamonds,
                        amount_paid
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    user_id,
                    session_id,
                    package["diamonds"],
                    package["price"]
                ))

        except sqlite3.Error:
            app.logger.exception("Payment fulfillment failed")

            return jsonify({
                "error": "Database error."
            }), 500

        print(
            f'Player {user_id} received '
            f'{package["diamonds"]} diamonds.'
        )

    return jsonify({"received": True}), 200

@app.get("/api/health")
def health():
    return jsonify({"status": "online"})


@app.get("/")
def homepage():
    return send_from_directory(WEBSITE, "index.html")


@app.get("/<path:filename>")
def website_files(filename):
    return send_from_directory(WEBSITE, filename)



if __name__ == "__main__":
    init_db()
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
