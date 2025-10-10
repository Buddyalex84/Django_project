
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import os
from django.conf import settings
BASE_DIR = settings.BASE_DIR
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_FOLDER = os.path.join(BASE_DIR, 'users')

@csrf_exempt
def input_name(request):
    if request.method == 'POST':
    
        try:
            data = json.loads(request.body)
            name = data.get('name')
            user_id = data.get("id")
            print(name,user_id)
        except json.JSONDecodeError:
            
            name = request.POST.get('name')
            user_id = request.POST.get('id')


        print(f'Recive name and ID: {name}: {user_id}')

        safe_name = str(user_id)
        user_dir = os.path.join(USER_FOLDER, safe_name)
        os.makedirs(user_dir, exist_ok=True)
          # File path (e.g., users/Alice/Alice.txt)
        file_path = os.path.join(user_dir, f"{safe_name}.json")
        print(file_path)
        data = {"user":{
    "Name": name,
    "ID": user_id
    }}

        try:
            try:
                with open(file_path, 'w') as f:
                    json.dump(data, f, indent=4)

     
            except Exception as e:
                print(f"Error writing JSON: {e}")
        except Exception as e:
            print(f"Error writing file: {e}")
            return JsonResponse({'error': 'Failed to write file'}, status=500)
            
        if not name and not id:
            print(f"name not provided: {name} and {user_id}")

            return JsonResponse({'error': 'Name or ID not provided'}, status=400)
        return JsonResponse({"message":" user created sucessfulluy"},status=200)
    else:
        return JsonResponse({'error': 'Only POST method allowed'}, status=405)


@csrf_exempt
def add_task(request):
    if request.method != 'POST':
        return JsonResponse({"error": "Only POST method allowed"}, status=405)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    # Accept both spellings if needed
    task_description = data.get('task_description') or data.get('task_discription')
    task_status = data.get('task_status', 'to-do')
    user_id = data.get('user_id')

    accepted_statuses = ["to-do", "in-progress", "blocked", "completed"]
    if task_status not in accepted_statuses:
        return JsonResponse({"error": "Invalid task_status"}, status=400)
    if not task_description or user_id is None:
        return JsonResponse({"error": "Missing task_description or user_id"}, status=400)

    
    user_id_str = str(user_id)

    
    base_dir = "/Users/anshverma/vscode/Django/Todo_list/Todo_app/users"  
    
    user_folder = os.path.join(base_dir, user_id_str)
    os.makedirs(user_folder, exist_ok=True)

   
    tasks_file = os.path.join(user_folder, "tasks.json")

    
    user_data = {"tasks": []}
    if os.path.exists(tasks_file):
        try:
            with open(tasks_file, 'r') as f:
                loaded = json.load(f)
            if isinstance(loaded, dict) and "tasks" in loaded and isinstance(loaded["tasks"], list):
                user_data = loaded
        except Exception as e:
            print(f"Could not load existing tasks file: {e}")
           

    
    new_task = {
        "task_description": task_description,
        "task_status": task_status,
        "user_id": user_id
    }
    user_data["tasks"].append(new_task)

    
    try:
        with open(tasks_file, 'w') as f:
            json.dump(user_data, f, indent=4)
    except Exception as e:
        return JsonResponse({"error": f"Failed to write task file: {e}"}, status=500)

    return JsonResponse({"message": "Task added successfully", "task": new_task})

@csrf_exempt
def update_task(request):
    if request.method != 'PUT':
        return JsonResponse({"error": "Only PUT method allowed"}, status=405)
    
    try:
        raw_body = request.body.decode('utf-8')
        print("Raw Body:", raw_body)
        data = json.loads(raw_body)
        print("Parsed Data:", data)
    except Exception as e:
        return JsonResponse({"error": f"Invalid JSON: {e}"}, status=400)

    user_id = data.get("user_id")
    task_index = data.get("task_index")
    new_description = data.get("task_description")
    new_status = data.get("task_status")

    print("user_id:", user_id)
    print("task_index:", task_index)

    if user_id is None or task_index is None:
        return JsonResponse({"error": "Missing user_id or task_index"}, status=400)
    
    accepted_status = ['to-do', 'completed', 'in-progress', 'blocked']
    
    if new_status and new_status not in accepted_status:
        return JsonResponse({"error": "Invalid task_status"}, status=400)
    
    base_dir = "/Users/anshverma/vscode/Django/Todo_list/Todo_app/users"
    user_folder = os.path.join(base_dir, str(user_id))
    task_file = os.path.join(user_folder, "tasks.json")
     
    if not os.path.exists(task_file):
        return JsonResponse({"error": "Tasks file not found for this user"}, status=404)
    
    try:
        with open(task_file, 'r') as f:
            data_file = json.load(f)
    except Exception as e:
        return JsonResponse({"error": f"Error reading file: {e}"}, status=500)
    
    tasks = data_file.get("tasks", [])
    
    if not (0 <= task_index < len(tasks)):
        return JsonResponse({"error": "Invalid task_index"}, status=400)
    
    # Update the fields
    if new_description:
        tasks[task_index]["task_description"] = new_description
    if new_status:
        tasks[task_index]["task_status"] = new_status

    try:
        with open(task_file, 'w') as f:
            json.dump({"tasks": tasks}, f, indent=4)
    except Exception as e:
        return JsonResponse({"error": f"Failed to save file: {e}"}, status=500)
    
    return JsonResponse({
        "message": "Task updated successfully",
        "updated_task": tasks[task_index]
    }, status=200)

@csrf_exempt
def delete_task(request):
    if request.method !="DELETE":
        return JsonResponse({"error":"Only Delete method allowed"},status=405)
    try:
        row_body= request.body.decode('utf-8')
        data = json.loads(row_body)
    except Exception as e:
        return JsonResponse({"error":f"Invalid JSON {e}"},status=400)
    user_id = data.get("user_id")
    task_index = data.get("task_index")
    task_description = data.get("task_description")

    if user_id is None:
        return JsonResponse({"error":"user_id not found"},status=400)
    
    BASE_DIR = "/Users/anshverma/vscode/Django/Todo_list/Todo_app/users"
    USER_FOLDER= os.path.join(BASE_DIR,str(user_id))
    task_file = os.path.join(USER_FOLDER,"tasks.JSON")
    
    if not os.path.exists(task_file):
        return JsonResponse({"error":"task file not found for this user"},status=404)
    try:
        with open(task_file,'r') as f:
            data_file=json.load(f)
    except Exception as e:
        return JsonResponse({"error":f"error reading file {e}"},status=500)
    tasks = data_file.get("tasks",[])
    
    if task_index is not None:
        if not(0<=task_index < len (tasks)):
            return JsonResponse({"error":"invalid task_index"},status=400)
        removed_task =  tasks.pop(task_index)
    elif task_description:
        removed_task = None
        for i, task in enumerate(tasks):
            if task.get("task_description") == task_description:
                removed_task = tasks.pop(i)
                break
        if removed_task is None:
            return JsonResponse({"error":"task with this description not found"},status=404)  
         
    else:
        return JsonResponse({"error","provide task_index or task_description to delete"},status=400)
    
    try:
        with open(task_file,'w') as f:
            json.dump({"task":task},f,indent=4)
    except Exception as e:
        return JsonResponse({"error":f"Faild to save file {e}"},status=500)
    
    return JsonResponse({
        "message":"Task deleted sucessfully",
        "deleted_task": removed_task
    })