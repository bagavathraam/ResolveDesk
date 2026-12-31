from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics.pairwise import cosine_similarity


# Training examples: (ticket text, category)
training_examples = [

    # TECHNICAL
    ("Website is not loading", "technical"),
    ("Application keeps crashing", "technical"),
    ("I am getting a server error", "technical"),
    ("Page is showing a blank screen", "technical"),
    ("Software is running very slowly", "technical"),
    ("The website is not responding", "technical"),
    ("I am facing a technical error", "technical"),
    ("Unable to upload a file", "technical"),
    ("The application has stopped working", "technical"),
    ("I am getting an unexpected error", "technical"),
    ("The page is not opening properly", "technical"),
    ("The system freezes frequently", "technical"),
    ("The website displays an error message", "technical"),
    ("Unable to download the report", "technical"),
    ("The application is not functioning", "technical"),
    ("The software crashes during usage", "technical"),
    ("I am facing a network connection error", "technical"),
    ("The website has a technical problem", "technical"),
    ("The dashboard is not displaying correctly", "technical"),
    ("The application takes too long to respond", "technical"),

    ("Website error", "technical"),
    ("Application error", "technical"),
    ("System not working", "technical"),
    ("Server not responding", "technical"),
    ("Page loading problem", "technical"),
    ("Software issue", "technical"),
    ("Website problem", "technical"),
    ("Application crashing", "technical"),
    ("Network problem", "technical"),
    ("Unable to open website", "technical"),

    # BILLING
    ("My payment was deducted twice", "billing"),
    ("I have a problem with my invoice", "billing"),
    ("Payment failed during checkout", "billing"),
    ("I was charged an incorrect amount", "billing"),
    ("I need a refund for my payment", "billing"),
    ("My subscription payment is pending", "billing"),
    ("I cannot complete the payment", "billing"),
    ("The transaction failed but money was deducted", "billing"),
    ("I want to know my outstanding balance", "billing"),
    ("My billing details are incorrect", "billing"),
    ("I did not receive my payment receipt", "billing"),
    ("I was charged for the wrong plan", "billing"),
    ("My credit card payment was declined", "billing"),
    ("I want to cancel my paid subscription", "billing"),
    ("There is an issue with my monthly bill", "billing"),
    ("I need a copy of my invoice", "billing"),
    ("My refund has not been processed", "billing"),
    ("The payment gateway is not accepting payment", "billing"),
    ("I was charged after cancelling my plan", "billing"),
    ("I need help with my subscription charges", "billing"),

    ("Payment failed", "billing"),
    ("Transaction failed", "billing"),
    ("Payment unsuccessful", "billing"),
    ("Unable to make payment", "billing"),
    ("Payment not completed", "billing"),
    ("Money deducted but transaction failed", "billing"),
    ("Payment error", "billing"),
    ("Transaction unsuccessful", "billing"),
    ("Online payment problem", "billing"),
    ("Payment declined", "billing"),
    ("Refund problem", "billing"),
    ("Invoice issue", "billing"),
    ("Wrong payment amount", "billing"),
    ("Subscription charges", "billing"),
    ("Payment not received", "billing"),

    # ACCOUNT
    ("I cannot log in to my account", "account"),
    ("I forgot my account password", "account"),
    ("I want to reset my password", "account"),
    ("My account has been locked", "account"),
    ("I cannot access my profile", "account"),
    ("I want to change my registered email", "account"),
    ("My account login is not working", "account"),
    ("I am unable to register a new account", "account"),
    ("I did not receive the account verification email", "account"),
    ("My username is not recognised", "account"),
    ("I want to update my profile details", "account"),
    ("I cannot verify my account", "account"),
    ("My account has been suspended", "account"),
    ("I need help changing my password", "account"),
    ("I want to delete my account", "account"),
    ("I am having trouble signing in", "account"),
    ("My profile information is incorrect", "account"),
    ("I cannot create a new user account", "account"),
    ("The password reset link is not working", "account"),
    ("I need to update my account information", "account"),

    ("Login procedure", "account"),
    ("How to login", "account"),
    ("How to log in", "account"),
    ("Unable to login", "account"),
    ("Login problem", "account"),
    ("Sign in procedure", "account"),
    ("How to access my account", "account"),
    ("Login instructions", "account"),
    ("Account login help", "account"),
    ("Unable to sign in", "account"),
    ("Forgot password", "account"),
    ("Password problem", "account"),
    ("Account access problem", "account"),
    ("Login issue", "account"),
    ("Account locked", "account"),

    # SERVICE
    ("I need help installing the software", "service"),
    ("Please assist me with product setup", "service"),
    ("I need guidance on configuring the application", "service"),
    ("I want to schedule a service appointment", "service"),
    ("Please help me activate my product", "service"),
    ("I need assistance with device installation", "service"),
    ("I want to request a service visit", "service"),
    ("Please guide me through the setup process", "service"),
    ("I need help using the software features", "service"),
    ("I want assistance with product maintenance", "service"),
    ("Please help me configure my device", "service"),
    ("I need support with software installation", "service"),
    ("I want to request professional assistance", "service"),
    ("Please help me get started with the product", "service"),
    ("I need guidance on operating the system", "service"),
    ("I want help setting up my application", "service"),
    ("Please arrange a technician for installation", "service"),
    ("I need assistance activating my service", "service"),
    ("I want to know how to use this product", "service"),
    ("Please provide setup instructions", "service"),

    ("Product installation", "service"),
    ("Software installation", "service"),
    ("Device setup", "service"),
    ("Product activation", "service"),
    ("Setup assistance", "service"),
    ("Installation help", "service"),
    ("Configuration help", "service"),
    ("How to use product", "service"),
    ("Service appointment", "service"),
    ("Technician assistance", "service"),

    # GENERAL
    ("I want to share my feedback", "general"),
    ("I have a general question", "general"),
    ("I would like to know more about your company", "general"),
    ("Thank you for your excellent support", "general"),
    ("I want to make a suggestion", "general"),
    ("Where can I find more information", "general"),
    ("I want to share my experience", "general"),
    ("I have a suggestion for improvement", "general"),
    ("I would like to provide a review", "general"),
    ("I want to express my opinion", "general"),
    ("I have some general feedback about your company", "general"),
    ("I would like to give you a recommendation", "general"),
    ("I want to know about your company history", "general"),
    ("Please provide general information", "general"),
    ("I have an enquiry about your organisation", "general"),
    ("I want to appreciate my customer support team", "general"),
    ("I would like to share my thoughts", "general"),
    ("I have a suggestion about your business", "general"),
    ("I want to know your business hours", "general"),
    ("I would like to submit a general enquiry", "general"),

    ("General enquiry", "general"),
    ("Customer feedback", "general"),
    ("Company information", "general"),
    ("Business hours", "general"),
    ("General question", "general"),
    ("Thank you", "general"),
    ("Product feedback", "general"),
    ("Suggestion", "general"),
    ("General information", "general"),
    ("Customer suggestion", "general"),
]


# Separate training data and labels
training_data = [item[0] for item in training_examples]
training_labels = [item[1] for item in training_examples]


# Machine learning model
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
    ("classifier", LogisticRegression(max_iter=1000))
])


# Train the model
model.fit(training_data, training_labels)


# Convert training examples into TF-IDF vectors
training_vectors = model.named_steps["tfidf"].transform(training_data)


# Prediction thresholds
CONFIDENCE_THRESHOLD = 0.48
SIMILARITY_THRESHOLD = 0.10


# Predict category with confidence
def predict_category_with_confidence(title, description):

    ticket_text = f"{title} {description}".strip()

    # Check whether the input contains enough meaningful words
    words = ticket_text.split()

    if len(words) < 2:
        return {
            "category": "general",
            "confidence": 0.0,
            "similarity": 0.0,
            "needs_review": True
        }

    # Convert ticket text into TF-IDF
    ticket_vector = model.named_steps["tfidf"].transform([ticket_text])

    # Calculate similarity with training examples
    similarities = cosine_similarity(
        ticket_vector,
        training_vectors
    )[0]

    max_similarity = float(similarities.max())

    # Get category probabilities
    probabilities = model.predict_proba([ticket_text])[0]

    predicted_index = probabilities.argmax()

    predicted_category = model.classes_[predicted_index]

    confidence = float(probabilities[predicted_index])

    # Check prediction reliability
    needs_review = (
        confidence < CONFIDENCE_THRESHOLD
        or max_similarity < SIMILARITY_THRESHOLD
    )

    # Use General as fallback when prediction is unreliable
    if needs_review:
        predicted_category = "general"

    return {
        "category": str(predicted_category),
        "confidence": confidence,
        "similarity": max_similarity,
        "needs_review": needs_review
    }


# Backward-compatible prediction function
def predict_category(title, description):

    result = predict_category_with_confidence(title, description)

    return result["category"]