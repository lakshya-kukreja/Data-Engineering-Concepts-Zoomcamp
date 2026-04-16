<details><summary>sudo apt-get update && sudo apt-get install -y gnupg software-properties-common wget</summary>
### Individual Components

* **sudo**
  * Stands for "SuperUser DO".
  * It runs the following command with root (administrative) privileges, which are required to modify system software.

* **apt-get update**
  * This tells the Advanced Package Tool (APT) to download the latest information about available software from the configured repositories.
  * It does not install new software; it simply refreshes the "catalog" on your machine.

* **&&**
  * A logical "AND" operator.
  * It ensures that the second command (`install`) only runs if the first command (`update`) finishes successfully without errors.

* **apt-get install**
  * The instruction to download and install specific software packages.

* **-y**
  * The "yes" flag.
  * It automatically answers "yes" to any prompts during the installation (such as "Do you want to continue?"), making the process non-interactive.

* **gnupg**
  * A tool for secure communication and data storage. In this context, it is used to verify the digital signatures of software packages to ensure they are authentic.

* **software-properties-common**
  * A package that provides scripts for managing software source repositories, such as the `add-apt-repository` command.

* **wget**
  * A command-line utility used to download files from the internet via HTTP, HTTPS, and FTP protocols.
</details>

```Bash
export JAVA_HOME=$(dirname $(dirname $(readlink -f $(which java))))
```
<details>

| Term | Purpose |
| :--- | :--- |
| **`export`** | Makes the variable available to child processes (other programs). Without it, only the current shell session knows the variable. |
| **`$( ... )`** | **Command Substitution**: Tells the shell to execute the command inside the parentheses and use its output as the value. |
| **`which java`** | Locates the `java` executable in the system path (usually returns a symlink like `/usr/bin/java`). |
| **`readlink -f`** | Follows symbolic links to the absolute source. This ensures you get the **actual** install path, not just a shortcut. |
| **`dirname`** | Removes the last level of a path. Running this **twice** moves from the executable (`/bin/java`) up to the root installation folder. |

</details>
