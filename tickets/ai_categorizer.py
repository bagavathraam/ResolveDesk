from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression


training_data = [
    # Technical issues
    "application is not working",
    "software keeps crashing",
    "system is showing an error",
    "website is not loading",
    "computer is running slowly",

    # Billing
    "payment failed",
    "I was charged twice",
    "invoice is incorrect",
    "refund has not arrived",
    "billing amount is wrong",

    # Account issues
    "I cannot log in",
    "forgot my password",
    "account is locked",
    "unable to reset password",
    "my account is not accessible",

    # Service requests
    "please install the software",
    "I need a new service",
    "request for product setup",
    "please configure my system",
    "need technical assistance",

    # General
    "I have a question",
    "need more information",
    "please contact me",
    "I want to give feedback",
    "general inquiry",

        # Technical
    "my application freezes frequently",
    "the software displays an unexpected error",
    "system performance is very slow",

    # Billing
    "I need a copy of my invoice",
    "my subscription payment was not processed",
    "please explain this charge",

    # Account
    "I need to change my account password",
    "my user account has been disabled",
    "I cannot access my profile",

    # Service
    "please help me install the application",
    "I need assistance setting up the product",
    "please arrange software configuration",

    # General
    "I would like to know more about your services",
    "how can I contact your support team",
    "I have some feedback about your product",
]

training_labels = [
    "technical", "technical", "technical", "technical", "technical",
    "billing", "billing", "billing", "billing", "billing",
    "account", "account", "account", "account", "account",
    "service", "service", "service", "service", "service",
    "general", "general", "general", "general", "general",

    "technical",
    "technical",
    "technical",

    "billing",
    "billing",
    "billing",

    "account",
    "account",
    "account",

    "service",
    "service",
    "service",

    "general",
    "general",
    "general",
]


model = Pipeline([
    ("vectorizer", TfidfVectorizer()),
    ("classifier", LogisticRegression())
])

model.fit(training_data, training_labels)


def predict_category(title, description):
    text = f"{title} {description}"
    return model.predict([text])[0]   