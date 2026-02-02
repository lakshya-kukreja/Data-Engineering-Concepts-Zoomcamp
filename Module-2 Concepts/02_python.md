# Flow Explaination:

- This script is a significant step up from my previous flow. Instead of just logging text, I am now running a real Python program inside an isolated environment (Docker) to fetch live data from the internet.

## Understanding the Infrastructure :

-taskRunner (The Engine):
    
    - Purpose: It tells Kestra how to execute the script.

    - Meaning: By using "type: io.kestra.plugin.scripts.runner.docker.Docker", you are telling Kestra: "Do not run this on my actual computer's Python. Instead, start a temporary Docker container and run the code inside that."

-containerImage (The Environment):

    - Purpose: It specifies the "OS" and "Python version" to use inside that container.

    - Meaning: "python:slim" is a lightweight, official version of Python. It ensures that the script runs the same way for everyone, regardless of what version of Python is installed on their local machine.

## Python Script Explanation :
```bash
 from kestra import Kestra: 
 ```

-   Imports the Kestra helper library. This allows your Python code to "talk" back to the Kestra UI (to send outputs and metrics).

```bash
import requests:
```
-   Imports a famous library used to make HTTP requests (like opening a webpage or calling an API).

```bash
def get_docker_image_downloads(image_name: str = "kestra/kestra"):
```

-   Defines a function that takes an image name as an input. It defaults to "kestra/kestra" if you don't provide one.

```bash
url = f"https://hub.docker.com/v2/repositories/{image_name}/":
```

-   Creates the web address (URL) for the Docker Hub API. This is where Docker stores the statistics for all images.

```bash
response = requests.get(url):
```

-   The script "visits" that URL and gets the data back.

```bash
data = response.json():
```

-   The API sends back a messy block of text called JSON. This line converts that text into a Python Dictionary so we can easily read specific parts.

```bash
downloads = data.get('pull_count', 'Not available'):
```

-   This looks for the specific key pull_count (which is the number of downloads) in the data. If it can't find it, it returns "Not available".

```bash
return downloads:
```

-   Sends the number back to the main part of the script.

```bash
outputs = { 'downloads': downloads }:
```

-   Creates a dictionary containing the result.

```bash
Kestra.outputs(outputs):
```

-   Crucial Step: This "pushes" the data out of the Python script and back into the Kestra UI. Because of this line, you will see a downloads value in the Outputs tab of your execution.

## The Most Important Part : Logs
### How to Identify it Like a Professional
-To debug like a senior data engineer, you should follow this "Top-Down" inspection process:

-Step A: The Exit Code
- First, look at the very bottom of the log. You see Command failed with exit code 1.

- Professional Insight: An exit code of 1 almost always means an unhandled exception in the application code (your Python script), rather than a system or Docker failure.

-Step B: The Traceback
- Scroll up until you see the Traceback. This is the map to your crime scene.


- Line Number: The log tells you exactly where it died: line 18, in <module>.


- The Culprit: It points directly to Kestra.metrics(...).

-Step C: The AttributeError
- The final line AttributeError: type object 'Kestra' has no attribute 'metrics' is the most important clue.

- Professional Insight: In Python, an AttributeError means you are trying to use a function name that doesn't exist in that library. This usually means you have a typo, a case-sensitivity error, or you are using an outdated version of the documentation.


Before you commit any `.log` file to a public repository, double-check that it doesn't contain:

  * **API Keys** or **Passwords**.
  * **Local file paths** that reveal your computer's username.
  * **IP addresses** of private servers.

  ## SECURITY : audit your logs before they go live:

1. The Quick "Search and Destroy" (Manual)

    You can use grep (on Mac/Linux) or Select-String (on Windows) to scan for common patterns. Run these in your terminal within the project folder:

    -   Search for common secrets: 
    ```bash
    grep -Ei "key|password|secret|token" ./logs/02_python.log
    ```

    -   Search for IP addresses: 
    ```bash
    grep -E -o "([0-9]{1,3}\.){3}[0-9]{1,3}" ./logs/02_python.log 
    ```
    -   Search for your local username: 
    ``` bash 
    grep "Users/YourName" ./logs/02_python.log 
    ```

2. Use a "Secret Scanner" (Automated)

    The industry standard is to use a tool that automatically detects high-entropy strings (random-looking characters like API keys).

    - truffleHog: One of the most popular tools for finding secrets hidden in your codebase or logs.

    - gitleaks: Specifically designed to scan your Git history for secrets before you push them to GitHub.

3. The "Pre-Commit" Guardrail (Proactive)

    Instead of checking every time, you can set up a Git Hook. This is a small script that runs every time you type git commit. If the script finds a secret or an IP address in your files, it prevents the commit from happening.



    #### How to set it up:

        Install the "pre-commit" framework.

        Add a ".pre-commit-config.yaml" file to your project.

        Include a hook like "detect-private-key".

    4.  Another way to handle:
    ```bash
    # This replaces the value after 'key:' with '[MASKED]'
    sed -i 's/key: [0-9a-zA-Z]*/key: [MASKED]/g' 02_python.log
    ```
    -   Evaluate: Is it a true "Secret"?
    -   If it's a Cache Key: Usually, these are just MD5/SHA hashes of your requirements.txt. They aren't "dangerous," but they do reveal your file structure.

    - If it's a Session Key/Token: If that "big number" starts with ghp_ (GitHub) or looks like a JWT (three sections separated by dots), stop immediately. That is a credential.

## Execution Logs

<details>
<summary>Click to view full Python logs</summary>

```text

[2026-01-31T08:10:08.071974Z DEBUG Using task runner 'io.kestra.plugin.scripts.runner.docker.Docker'
2026-01-31T08:10:08.107084Z TRACE Provided 0 input(s).
2026-01-31T08:10:08.168381Z WARN No Python Version found. Using default version: '3.13'
2026-01-31T08:10:08.193727Z DEBUG Restoring python dependencies cache for key: [MASKED]
2026-01-31T08:10:09.470660Z DEBUG Cache restored successfully
2026-01-31T08:10:09.485941Z DEBUG Installed dependencies: amazon-ion==0.13.0, certifi==2026.1.4, charset-normalizer==3.4.4, idna==3.11, kestra==1.2.0, python-dateutil==2.9.0.post0, requests==2.32.5, six==1.17.0, urllib3==2.6.3
2026-01-31T08:10:09.497881Z TRACE Provided 1 input(s).
2026-01-31T08:10:10.724652Z TRACE Container created: 60559dc7f2ee0ffe3a4bd17af3187aa4089c97c103e2c951def2e80f7340ee8c
2026-01-31T08:10:10.810437Z TRACE Volume created: d2ae9c3fec3a878cee83641272ffa0fbf6068f60b7d8f055d0933cb3893d4e60
2026-01-31T08:10:13.213905Z DEBUG Starting command with container id 60559dc7f2ee0ffe3a4bd17af3187aa4089c97c103e2c951def2e80f7340ee8c [/bin/sh -c set -e
python /tmp/kestra-wd/tmp/5TVfPq1lOZiFMx833T3yUl/11305328431647775291.py]
2026-01-31T08:10:17.447907Z ERROR Traceback (most recent call last):
2026-01-31T08:10:17.448699Z ERROR   File "/tmp/kestra-wd/tmp/5TVfPq1lOZiFMx833T3yUl/11305328431647775291.py", line 18, in <module>
2026-01-31T08:10:17.449140Z ERROR     kestra.metric({'name': 'docker.downloads', 'type': 'counter', 'value': downloads})
2026-01-31T08:10:17.449697Z ERROR     ^^^^^^
2026-01-31T08:10:17.450419Z ERROR NameError: name 'kestra' is not defined. Did you mean: 'Kestra'?
2026-01-31T08:10:19.370397Z TRACE Container deleted: 60559dc7f2ee0ffe3a4bd17af3187aa4089c97c103e2c951def2e80f7340ee8c
2026-01-31T08:10:19.406543Z TRACE Volume deleted: d2ae9c3fec3a878cee83641272ffa0fbf6068f60b7d8f055d0933cb3893d4e60
2026-01-31T08:10:19.409331Z TRACE Captured 0 output file(s).
2026-01-31T08:10:19.422784Z ERROR io.kestra.core.models.tasks.runners.TaskException: Command failed with exit code 1
2026-01-31T08:10:19.422784Z ERROR Command failed with exit code 1
2026-01-31T08:10:19.422784Z TRACE io.kestra.core.models.tasks.RunnableTaskException: io.kestra.core.models.tasks.runners.TaskException: Command failed with exit code 1
	at io.kestra.plugin.scripts.exec.scripts.runners.CommandsWrapper.run(CommandsWrapper.java:203)
	at io.kestra.plugin.scripts.python.Script.run(Script.java:359)
	at io.kestra.plugin.scripts.python.Script.run(Script.java:31)
	at io.kestra.worker.WorkerTaskCallable.doCall(WorkerTaskCallable.java:81)
	at io.kestra.worker.AbstractWorkerCallable.call(AbstractWorkerCallable.java:64)
	at io.kestra.worker.WorkerSecurityService.callInSecurityContext(WorkerSecurityService.java:10)
	at io.kestra.worker.DefaultWorker.lambda$callJob$19(DefaultWorker.java:980)
	at io.kestra.core.trace.NoopTracer.inCurrentContext(NoopTracer.java:15)
	at io.kestra.worker.DefaultWorker.callJob(DefaultWorker.java:976)
	at io.kestra.worker.DefaultWorker.runAttempt(DefaultWorker.java:934)
	at io.kestra.worker.DefaultWorker.run(DefaultWorker.java:728)
	at io.kestra.worker.DefaultWorker.handleTask(DefaultWorker.java:379)
	at io.kestra.worker.DefaultWorker.lambda$run$8(DefaultWorker.java:294)
	at io.micrometer.core.instrument.internal.TimedRunnable.run(TimedRunnable.java:49)
	at java.base/java.util.concurrent.ThreadPoolExecutor.runWorker(Unknown Source)
	at java.base/java.util.concurrent.ThreadPoolExecutor$Worker.run(Unknown Source)
	at java.base/java.lang.Thread.run(Unknown Source)
Caused by: io.kestra.core.models.tasks.runners.TaskException: Command failed with exit code 1
	at io.kestra.plugin.scripts.runner.docker.Docker.run(Docker.java:597)
	at io.kestra.plugin.scripts.exec.scripts.runners.CommandsWrapper.run(CommandsWrapper.java:183)
	... 16 more
]
```
</details>

## Exception handling is essentially Damage Control.

- Think of your code like a car driving down a highway.

- Without Exception Handling: If you hit a pothole (an error), the wheels fall off, the engine explodes, and the car stops dead in the middle of the road.

- With Exception Handling: If you hit a pothole, the car feels a bump, a warning light turns on (the log), and the car switches to "spare tire mode" (returns 0) so you can still drive home.

In Data Engineering, we use it for three main reasons:

1. To Prevent "The Crash"
In your specific script, you are connecting to the Docker Hub API.

    - The Risk: What if your internet disconnects for 1 second? What if Docker Hub is down for maintenance?

    - Without try/except: Your script stops immediately at line 6. The lines below it (sending outputs, sending metrics) never happen. The entire Kestra flow turns Red (Failed).

    -  With try/except: The script catches the error, says "Oops, the API is down," and keeps running.

2. To Provide a "Fallback" Value
Notice this part of your code:

``` Python
except Exception as e:
    return 0  # <--- The Fallback
```
#### This is crucial for dashboards.

-   If the API fails, you don't want your graph to show a broken error message.


-   Instead, you return 0. This allows your dashboard to keep rendering, maybe showing a flat line for that hour. It is better to have "missing data" (0) than a "broken pipeline."

3. To Debug "Why" it Failed
You added this line:

```Python
print(f"DEBUG: API Call failed because: {e}")
```

-    The Problem: Sometimes code fails silently or gives a generic "Exit Code 1".

-   The Solution: By printing e (the actual error message), you can look at the Logs and see exactly what happened: "Connection Refused" vs "404 Not Found" vs "Timeout".




![ Output](./images/5.png)