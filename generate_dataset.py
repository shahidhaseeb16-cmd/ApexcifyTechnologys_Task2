import json
import random
import os

# REAL FAQ DATA (HIGH QUALITY)
faq_templates = [
    {
        "category": "Account",
        "question": "How do I reset my password?",
        "answer": [
            "Go to login page",
            "Click 'Forgot Password'",
            "Enter your email",
            "Check your email for reset link",
            "Create new password"
        ]
    },
    {
        "category": "Account",
        "question": "How do I create a new account?",
        "answer": [
            "Click on Sign Up",
            "Enter your name and email",
            "Create password",
            "Verify email",
            "Login to your account"
        ]
    },
    {
        "category": "Payment",
        "question": "What payment methods do you accept?",
        "answer": [
            "We accept Visa and MasterCard",
            "You can also use PayPal",
            "Google Pay and Apple Pay are supported",
            "Bank transfer is also available"
        ]
    },
    {
        "category": "Payment",
        "question": "How do I request a refund?",
        "answer": [
            "Go to My Orders",
            "Select your order",
            "Click Request Refund",
            "Submit request",
            "Wait for confirmation email"
        ]
    },
    {
        "category": "Shipping",
        "question": "How do I track my order?",
        "answer": [
            "Go to Orders section",
            "Click on your order",
            "Copy tracking number",
            "Open tracking page",
            "Paste tracking number"
        ]
    },
    {
        "category": "Support",
        "question": "How do I contact support?",
        "answer": [
            "Go to Contact Us page",
            "Choose Email or Chat",
            "Write your issue",
            "Submit request",
            "Wait for reply"
        ]
    },
]

# VARIATIONS
variation_patterns = [
    "please {}",
    "can you {}",
    "i want to {}",
    "help me to {}",
    "how can i {}",
    "guide me to {}",
    "tell me {}",
    "steps to {}",
    "procedure to {}",
    "method for {}"
]

# BUILD STEP ANSWER
def format_answer(steps):
    text = "Follow these steps:\n"
    for i, step in enumerate(steps, 1):
        text += f"{i}. {step}\n"
    text += "\nIf you still face issues, contact support."
    return text


# GENERATE DATASET

def generate_dataset(n=300):
    dataset = []

    for i in range(1, n + 1):
        base = random.choice(faq_templates)

        # Create variations
        variations = []
        for pattern in variation_patterns:
            variations.append(pattern.format(base["question"].lower()))

        # Add slight random noise
        variations += [
            base["question"].lower(),
            base["question"].replace("How do I", "How can I"),
            base["question"].replace("How do I", "Tell me how to")
        ]

        item = {
            "id": i,
            "category": base["category"],
            "question": base["question"],
            "variations": list(set(variations)),  # remove duplicates
            "answer": format_answer(base["answer"])
        }

        dataset.append(item)

    # Ensure folder exists
    os.makedirs("data", exist_ok=True)

    with open("data/faqs.json", "w", encoding="utf-8") as f:
        json.dump({"faqs": dataset}, f, indent=2)

    print(f"✅ Generated {n} high-quality FAQs!")



# RUN

generate_dataset(300)