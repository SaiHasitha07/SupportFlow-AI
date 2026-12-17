import os
import datetime
from typing import Optional, Dict, Tuple

from .kb_manager import kb_manager
from .models import KBArticle

FEATURE_LOG_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'feature_requests.log')


# --- Intent & Sentiment Helpers ---

def classify_intent(query: str) -> str:
    q = query.lower()

    feature_words = ["feature", "add ", "request", "suggestion", "dark mode", "would be nice", "improve", "wishlist"]
    sales_words = ["price", "pricing", "plan", "enterprise", "buy", "purchase", "demo", "quote", "upgrade", "sales"]
    support_words = ["error", "bug", "issue", "help", "reset", "password", "login", "billing", "invoice", "payment", "install", "stuck", "failed", "api", "rate limit", "429", "how do i", "not working"]

    if any(w in q for w in feature_words):
        return "Product Feature Request"
    if any(w in q for w in sales_words):
        return "Sales Lead"
    if any(w in q for w in support_words):
        return "Technical Support"

    return "General Inquiry"


def extract_feature_details(query: str) -> str:
    cleaned = query.strip()
    if len(cleaned) < 5:
        return "No specific feature identified"
    return cleaned[0].upper() + cleaned[1:]


def log_feature_request(query: str, feature_summary: str):
    timestamp = datetime.datetime.now().isoformat()
    log_entry = f"[{timestamp}] Feature Summary: {feature_summary}\nOriginal Query: {query}\n---\n"
    try:
        os.makedirs(os.path.dirname(FEATURE_LOG_FILE), exist_ok=True)
        with open(FEATURE_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        print(f"Logged feature request: {feature_summary}")
    except Exception as e:
        print(f"Error logging feature request: {e}")


def check_missing_sales_info(query: str) -> Optional[str]:
    if "company" in query.lower() or "organization" in query.lower():
        return None
    return "Could you please provide your company name?"


def analyze_sentiment(query: str) -> str:
    q = query.lower()
    very_negative_words = ["hate", "terrible", "worst", "awful", "scam", "useless", "angry", "furious", "unacceptable"]
    negative_words = ["bad", "slow", "broken", "frustrated", "annoying", "problem", "failed", "error", "stuck"]
    positive_words = ["thanks", "thank you", "great", "awesome", "love", "good", "helpful", "nice"]

    if any(w in q for w in very_negative_words):
        return "very negative"
    if any(w in q for w in negative_words):
        return "negative"
    if any(w in q for w in positive_words):
        return "positive"
    return "neutral"


# --- Main Orchestration Logic ---

def process_customer_inquiry(query: str) -> Tuple[str, str, bool, Optional[str], Optional[KBArticle], Dict]:
    """
    Processes the customer inquiry for Hasitha SupportFlow and returns:
    (response_message, intent, needs_escalation, escalation_reason, kb_article_found, debug_info)
    """
    response_message = "I'm sorry, I'm having trouble understanding your request right now."
    needs_escalation = False
    escalation_reason = None
    kb_article_found: Optional[KBArticle] = None
    debug_info = {'platform': 'Hasitha SupportFlow'}

    intent = classify_intent(query)
    debug_info['intent_classification_final'] = intent

    sentiment = analyze_sentiment(query)
    debug_info['sentiment_final'] = sentiment

    if sentiment == "very negative":
        needs_escalation = True
        escalation_reason = "Very negative sentiment detected."

    if intent == "Technical Support":
        kb_article = kb_manager.search_kb(query, top_k=1, threshold=0.5)
        debug_info['kb_search_query'] = query
        if kb_article:
            kb_article_found = kb_article
            response_message = (
                f"Thanks for reaching out to Hasitha SupportFlow! Regarding your question about '{kb_article.topic}', "
                f"here's some information: {kb_article.answer}\n\n"
                "Does this resolve your issue?"
            )
            if not needs_escalation:
                escalation_reason = "Awaiting user confirmation on KB solution."
            debug_info['kb_article_found'] = kb_article.model_dump()
        else:
            response_message = (
                "Thanks for your query. I couldn't find an immediate answer in our knowledge base, "
                "but I've routed your request to our Hasitha SupportFlow Technical Support team. "
                "They will get back to you shortly."
            )
            if not needs_escalation:
                needs_escalation = True
                escalation_reason = "KB search failed for technical support query."
            debug_info['kb_search_result'] = "No relevant article found or score too low."

    elif intent == "Product Feature Request":
        feature_summary = extract_feature_details(query)
        debug_info['extracted_feature_final'] = feature_summary

        if feature_summary != "No specific feature identified":
            log_feature_request(query, feature_summary)
            response_message = (
                f"Thank you for your suggestion! We've logged your feature request for: "
                f"'{feature_summary}' for the Hasitha SupportFlow product team to review."
            )
        else:
            response_message = (
                "Thanks for your feedback! Could you please provide more details about the feature you'd like to see on Hasitha SupportFlow?"
            )

    elif intent == "Sales Lead":
        response_message = (
            "Thanks for your interest in Hasitha SupportFlow! Our sales team will be in touch soon. "
        )
        missing_info_question = check_missing_sales_info(query)
        if missing_info_question:
            response_message += f"In the meantime, {missing_info_question.lower()} "
            if not needs_escalation:
                escalation_reason = "Awaiting more information from potential sales lead."
        else:
            response_message += (
                "In the meantime, could you tell us more about your needs? For example, "
                "how many team members do you have, or what specific challenges are you trying to solve?"
            )
            if not needs_escalation:
                needs_escalation = True
                escalation_reason = "Sales lead identified and initial info gathered."
        debug_info['sales_info_check'] = "Company name present" if not missing_info_question else "Company name missing"

    elif intent == "General Inquiry":
        response_message = (
            "Thanks for contacting Hasitha SupportFlow. I'm not sure how to help with that directly. "
            "I've routed your request to our general support team. "
            "They will get back to you shortly."
        )
        if not needs_escalation:
            needs_escalation = True
            escalation_reason = "General inquiry requiring human review."

    if needs_escalation and not escalation_reason:
        escalation_reason = "Escalation triggered by unhandled condition or complex query."

    return response_message, intent, needs_escalation, escalation_reason, kb_article_found, debug_info
