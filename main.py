import os
import time
import threading
from collections import defaultdict
import multiprocessing
from collections import defaultdict


# Версія з threading (багатопотоковість)
search_words = ['python', 'data', 'error']  # Задане ключове слово
results_threading = defaultdict(list)
lock = threading.Lock()


def search_in_files_thread(file_list):
    for filepath in file_list:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read().lower()
                for word in search_words:
                    if word in content:
                        with lock:
                            results_threading[word].append(filepath)
        except Exception as e:
            print(f"❌ Error reading file {filepath}: {e}")


def run_threading_version(directory):
    files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.txt')]
    num_threads = 4
    chunk_size = len(files) // num_threads + 1
    threads = []

    start_time = time.time()

    for i in range(num_threads):
        chunk = files[i*chunk_size:(i+1)*chunk_size]
        t = threading.Thread(target=search_in_files_thread, args=(chunk,))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    print(f"\n Threading time: {time.time() - start_time:.2f} seconds")
    return dict(results_threading)



# Версія з multiprocessing (багатопроцесність)
def search_in_files_process(file_list, search_words, queue):
    local_result = defaultdict(list)
    for filepath in file_list:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read().lower()
                for word in search_words:
                    if word in content:
                        local_result[word].append(filepath)
        except Exception as e:
            print(f"❌ Error reading file {filepath}: {e}")
    queue.put(local_result)


def run_multiprocessing_version(directory):
    files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.txt')]
    num_processes = 4
    chunk_size = len(files) // num_processes + 1
    processes = []
    queue = multiprocessing.Queue()

    start_time = time.time()

    for i in range(num_processes):
        chunk = files[i*chunk_size:(i+1)*chunk_size]
        p = multiprocessing.Process(target=search_in_files_process, args=(chunk, search_words, queue))
        p.start()
        processes.append(p)

    combined_result = defaultdict(list)

    for _ in processes:
        local_result = queue.get()
        for word, files in local_result.items():
            combined_result[word].extend(files)

    for p in processes:
        p.join()

    print(f"\nMultiprocessing time: {time.time() - start_time:.2f} seconds")
    return dict(combined_result)

def print_results(results):
    for word, files in results.items():
        print(f"\nСлово: '{word}' знайдено у файлах:")
        for file in files:
            print(f" {file}")

# Запуск
if __name__ == '__main__':
    folder = 'texts'

    print("===== Threading version =====")
    threading_result = run_threading_version(folder)
    print_results(threading_result)

    print("\n===== Multiprocessing version =====")
    multiprocessing_result = run_multiprocessing_version(folder)
    print_results(multiprocessing_result)

