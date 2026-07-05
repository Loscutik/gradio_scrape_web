import gradio as gr

import sys
sys.path.append('/Users/admin/miniforge3/envs/cs/lib/python3.12/site-packages')
from icecream import ic

with gr.Blocks() as demo:
    track_count = gr.State([1,2,3,4])


    @gr.render(inputs=track_count)
    def render_tracks(count):
        print(f'{count=}')
        cs = []
        with gr.Row(key="tracks_row"):
            for i in  count:
                print(f'{i=}')
                c=gr.Textbox( interactive=True, key=f'track{i}')
                cs.append(c)
                # to_del = gr.Number()
                del_track_btn = gr.Button("del Track")
                @del_track_btn.click(inputs=None, outputs=[track_count])
                def del_(idx=i):
                    count.remove(idx)
                    return count
 
        print(f'{cs=}')    
        add_track_btn = gr.Button("Add Track")
        @add_track_btn.click(inputs=track_count, outputs=[track_count])
        def add(count):
            if count:
                last=count[-1]
            else:
                last=0
            count.append(last+1)
            return count
        
        
        @fill_btn.click(inputs=None, outputs=cs)
        def fill():
            return [f'key={c.key} - {i=}' for i, c in zip(count, cs)]
            
    fill_btn = gr.Button("Fill Tracks")              


demo.launch()

# with gr.Blocks() as demo:

#     tasks = gr.State([])
#     new_task = gr.Textbox(label="Task Name", autofocus=True, max_lines=1)

#     def add_task(tasks, new_task_name):
#         return tasks + [{"name": new_task_name, "complete": False}], ""

#     new_task.submit(add_task, [tasks, new_task], [tasks, new_task])

#     @gr.render(inputs=tasks)
#     def render_todos(task_list):
#         complete = [task for task in task_list if task["complete"]]
#         incomplete = [task for task in task_list if not task["complete"]]
#         gr.Markdown(f"### Incomplete Tasks ({len(incomplete)})", key='mi')
#         for task in incomplete:
#             with gr.Row(key=f'r-{task['name']}'):
#                 t = gr.Textbox(task['name'], show_label=False, container=False, key=f'{task['name']}')
#                 print(f'incompl {t=}')
#                 done_btn = gr.Button("Done", scale=0, key=f'dn-{task['name']}')
#                 def mark_done(task=task):
#                     task["complete"] = True
#                     return task_list
#                 done_btn.click(mark_done, None, [tasks])

#                 delete_btn = gr.Button("Delete", scale=0, variant="stop", key=f'dl-{task['name']}')
#                 def delete(task=task):
#                     task_list.remove(task)
#                     return task_list
#                 delete_btn.click(delete, None, [tasks])

#         gr.Markdown(f"### Complete Tasks ({len(complete)})", key=f'mc')
#         for task in complete:
#             t = gr.Textbox(task['name'], show_label=False, container=False, key=f'{task['name']}')
#             print(f'compl {t=}')

# demo.launch()