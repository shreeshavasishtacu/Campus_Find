from datetime import date

FIELDS = ("id", "name", "category", "description", "location", "date", "type", "status")


class Record:
    def __init__(self, *values):
        for field, value in zip(FIELDS, values):
            setattr(self, field, value)


def normalize(text):
    return " ".join(str(text).lower().split())


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, value):
        node = Node(value)
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1

    def remove(self, match):
        previous, node = None, self.head
        while node:
            if match(node.value):
                if previous:
                    previous.next = node.next
                else:
                    self.head = node.next
                if node is self.tail:
                    self.tail = previous
                self.size -= 1
                return node.value
            previous, node = node, node.next
        return None

    def __iter__(self):
        node = self.head
        while node:
            yield node.value
            node = node.next


class HashTable:
    def __init__(self, capacity=17):
        self.buckets = [LinkedList() for _ in range(capacity)]
        self.size = 0

    def _bucket(self, key):
        code = 0
        for char in str(key):
            code = (code * 31 + ord(char)) % len(self.buckets)
        return self.buckets[code]

    def _entry(self, key):
        for entry in self._bucket(key):
            if entry[0] == key:
                return entry
        return None

    def get(self, key):
        entry = self._entry(key)
        return entry[1] if entry else None

    def put(self, key, value):
        entry = self._entry(key)
        if entry:
            entry[1] = value
            return
        if self.size >= 2 * len(self.buckets):
            self._grow()
        self._bucket(key).append([key, value])
        self.size += 1

    def remove(self, key):
        if self._bucket(key).remove(lambda entry: entry[0] == key):
            self.size -= 1

    def _grow(self):
        old = self.buckets
        self.buckets = [LinkedList() for _ in range(2 * len(old) + 1)]
        for bucket in old:
            for entry in bucket:
                self._bucket(entry[0]).append(entry)


class Queue:
    def __init__(self):
        self.items = LinkedList()

    def enqueue(self, value):
        self.items.append(value)

    def peek(self):
        return self.items.head.value if self.items.head else None

    def dequeue(self):
        return self.items.remove(lambda value: True)


class Stack:
    def __init__(self):
        self.top = None

    def push(self, value):
        node = Node(value)
        node.next = self.top
        self.top = node

    def peek(self):
        return self.top.value if self.top else None

    def pop(self):
        if not self.top:
            return None
        value = self.top.value
        self.top = self.top.next
        return value


def linear_search(records, field, term):
    term = normalize(term)
    found, comparisons = [], 0
    for record in records:
        comparisons += 1
        if term in normalize(getattr(record, field)):
            found.append(record)
    return found, comparisons


def bubble_sort(items, key):
    result = [item for item in items]
    comparisons = 0
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for i in range(end):
            comparisons += 1
            if key(result[i]) > key(result[i + 1]):
                result[i], result[i + 1] = result[i + 1], result[i]
                swapped = True
        if not swapped:
            break
    return result, comparisons


def insertion_sort(items, key):
    result = [item for item in items]
    comparisons = 0
    for i in range(1, len(result)):
        current = result[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if key(result[j]) <= key(current):
                break
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result, comparisons


def score(lost, found):
    points, reasons = 0, []
    found_words = normalize(found.name).split()
    shared = [word for word in normalize(lost.name).split() if word in found_words]
    if shared:
        points += 3 * len(shared)
        reasons.append("name words: " + ", ".join(shared))
    if normalize(lost.location) == normalize(found.location):
        points += 2
        reasons.append("same location")
    gap = (date.fromisoformat(found.date) - date.fromisoformat(lost.date)).days
    if 0 <= gap <= 7:
        points += 1
        reasons.append(f"found {gap} day(s) after loss")
    return points, reasons


class Registry:
    def __init__(self):
        self.records = LinkedList()
        self.by_id = HashTable()
        self.by_name = HashTable()
        self.found = HashTable()

    def _index(self, table, key, record):
        group = table.get(key)
        if not group:
            group = LinkedList()
            table.put(key, group)
        group.append(record)

    def _unindex(self, table, key, record):
        group = table.get(key)
        if group:
            group.remove(lambda item: item is record)
            if not group.size:
                table.remove(key)

    def _link(self, record):
        self.by_id.put(record.id, record)
        self._index(self.by_name, normalize(record.name), record)
        if record.type == "found":
            self._index(self.found, normalize(record.category), record)

    def _unlink(self, record):
        self.by_id.remove(record.id)
        self._unindex(self.by_name, normalize(record.name), record)
        self._unindex(self.found, normalize(record.category), record)

    def add(self, record):
        self.records.append(record)
        self._link(record)

    def update(self, record, changes):
        self._unlink(record)
        for field, value in changes:
            setattr(record, field, value)
        self._link(record)

    def delete(self, record_id):
        record = self.by_id.get(record_id)
        if record:
            self.records.remove(lambda item: item is record)
            self._unlink(record)
        return record

    def suggest(self, lost):
        matches = []
        for found in self.found.get(normalize(lost.category)) or []:
            if found.status == "open":
                points, reasons = score(lost, found)
                if points:
                    matches.append((points, found, reasons))
        ranked, _ = insertion_sort(matches, lambda match: -match[0])
        return ranked
