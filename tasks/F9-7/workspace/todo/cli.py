from todo import store


def main(argv):
    items = store.load()
    if argv[:1] == ["add"]:
        items.append({"done": False, "text": " ".join(argv[1:])})
        store.save(items)
    elif argv[:1] == ["done"]:
        items[int(argv[1]) - 1]["done"] = True
        store.save(items)
    elif argv[:1] == ["list"]:
        for n, i in enumerate(items, 1):
            print(f"{n}. [{'x' if i['done'] else ' '}] {i['text']}")
    else:
        print("usage: python -m todo add TEXT | list | done N")
        return 2
    return 0
