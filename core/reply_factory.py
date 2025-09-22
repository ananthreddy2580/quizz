
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''
    if not answer:
        return False, "Answer cannot be empty."

    answers = session.get('quiz_answers', {})

    answers[current_question_id] = answer
    session['quiz_answers'] = answers
    session.modified = True

    return True, "Answer recorded successfully."


def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    Returns the next question text and its id.
    If no more questions, returns None and -1.
    '''

    try:
        current_index = next(
            i for i, q in enumerate(PYTHON_QUESTION_LIST) if q['id'] == current_question_id
        )
    except StopIteration:
        current_index = -1

    next_index = current_index + 1

    if next_index < len(PYTHON_QUESTION_LIST):
        next_question = PYTHON_QUESTION_LIST[next_index]
        return next_question['question'], next_question['id']
    else:
        return None, -1



def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''

    user_answers = session.get('quiz_answers', {})

    total_questions = len(PYTHON_QUESTION_LIST)

    correct_count = 0
    for question in PYTHON_QUESTION_LIST:
        qid = question['id']
        correct_answer = question.get('correct_answer')
        user_answer = user_answers.get(qid)
        if user_answer is not None and user_answer == correct_answer:
            correct_count += 1

    score_percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0

    result_message = (
        f"You answered {correct_count} out of {total_questions} questions correctly.\n"
        f"Your score: {score_percentage:.2f}%\n"
    )

    if score_percentage == 100:
        result_message += "Perfect score! 🎉"
    elif score_percentage >= 75:
        result_message += "Great job! 👍"
    elif score_percentage >= 50:
        result_message += "Good effort! 😊"
    else:
        result_message += "Keep practicing! 💪"

    return result_message

