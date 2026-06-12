import time
import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from core.models import MainModel, LogModel

@receiver(post_save, sender=MainModel)
def main_model_post_save_handler(sender, instance, created, **kwargs):
    print("\n--- [Signal Receiver Started] ---")
    
    # Printing current thread ID to see if it matches the caller
    current_thread_id = threading.get_ident()
    print(f"[Signal Thread ID]: {current_thread_id}")
    
    # Putting a 2 second sleep here to see if the main caller gets delayed or not
    print("[Signal] Artificial sleep starting for 2 seconds...")
    time.sleep(2)
    print("[Signal] Artificial sleep finished.")
    
    # Writing a database row inside the signal to check for transaction matching later
    LogModel.objects.create(message=f"Logged for {instance.name} inside signal")
    print("[Signal] LogModel entry created inside signal handler.")
    
    print("--- [Signal Receiver Finished] ---\n")