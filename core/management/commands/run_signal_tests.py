import time
import threading
from django.core.management.base import BaseCommand
from django.db import transaction
from core.models import MainModel, LogModel

class Command(BaseCommand):
    help = "Runs reproducible tests for Django signals behavior."

    def handle(self, *args, **options):
        # Cleaning the database so previous runs don't interfere
        MainModel.objects.all().delete()
        LogModel.objects.all().delete()

        print("==================================================")
        print("RUNNING DJANGO SIGNALS TEST SUITE")
        print("==================================================")

        # Q1 & Q2 Test Case: Sync/Async and Threads
        print("\n>>> Scenario 1: Checking Sync/Async and Thread Matching")
        caller_thread_id = threading.get_ident()
        print(f"[Caller Thread ID]: {caller_thread_id}")
        
        start_time = time.time()
        print("[Caller] Saving MainModel instance...")
        
        # This will trigger our post_save signal
        MainModel.objects.create(name="Test Instance 1")
        
        end_time = time.time()
        duration = end_time - start_time
        print(f"[Caller] Save operation completed in {duration:.2f} seconds.")

        # Q3 Test Case: Transaction Isolation & Rollbacks
        print("\n>>> Scenario 2: Checking Transaction Rollback")
        print(f"Initial counts -> MainModel: {MainModel.objects.count()}, LogModel: {LogModel.objects.count()}")

        try:
            with transaction.atomic():
                print("[Caller] Inside atomic transaction block. Creating MainModel instance...")
                MainModel.objects.create(name="Test Instance 2")
                
                print("[Caller] Triggering an exception to force rollback...")
                raise ValueError("Simulated database failure context")
        except ValueError:
            print("[Caller] Exception caught successfully.")

        # Let's count if anything stayed in the database or got dropped
        main_count = MainModel.objects.filter(name="Test Instance 2").count()
        log_count = LogModel.objects.filter(message__contains="Test Instance 2").count()
        
        print(f"\nPost-Rollback counts -> MainModel: {main_count}, LogModel: {log_count}")
        print("==================================================")