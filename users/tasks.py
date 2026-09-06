from celery import shared_task


@shared_task
def send_welcome_email(user_email):
    print(f"[WELCOME EMAIL] Sent to {user_email}: Welcome to ArticleHub!")
    return f"Welcome email sent to {user_email}"