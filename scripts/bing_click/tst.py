with open("prompts.txt", "r", encoding='utf8') as f:
        prompts = f.readlines()
print(prompts[:5])
print(len(prompts[0]))
for c in prompts[0]:
    print(f'{c}-', end='|')
print('======')
