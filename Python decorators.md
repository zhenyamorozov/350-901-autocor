Add extra behavior to a function without modifying the function itself.

Example: automatically print a message before and after any function runs.

``` python
def announce(func):
    def wrapper():
        print("Starting...")
        func()
        print("Done.")
    return wrapper

@announce
def say_hello():
    print("Hello!")

say_hello()
```

```
Starting...
Hello!
Done.
```