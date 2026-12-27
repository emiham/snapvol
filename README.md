# snapvol

Small program to adjust [Snapcast](https://github.com/badaix/snapcast) volume using [python-snapcast](https://github.com/happyleavesaoc/python-snapcast).

## Usage

### CLI

```
usage: snapvol [-h] [-H HOST] [-V] ACTION ...

Control Snapcast volume

positional arguments:
  ACTION
    list (l)         show client info
    volume (vol, v)  change volume: +5, -5 for relative volumes, 5 for absolute
    mute (m)         toggle (default), mute or unmute. If the target clients have mixed states all clients will be muted.
    rename           rename one client or group
    interactive (i)  interactive mixer

options:
  -h, --help         show this help message and exit
  -H, --host HOST    Snapserver host
  -V, --version      show program's version number and exit
```

### Interactive mode

![Interactive mode](screenshot.png)

## Installation

```bash
pip install snapvol
```

### Shell completion

Enable completion for the current shell with one of these commands. To keep
it enabled, add the corresponding line to your shell's startup file. The
`register-python-argcomplete` command comes with the argcomplete dependency.

```bash
# Bash
eval "$(register-python-argcomplete --shell bash snapvol)"

# Zsh (after compinit)
eval "$(register-python-argcomplete --shell zsh snapvol)"

# Fish
register-python-argcomplete --shell fish snapvol | source
```

Tab after `-c` or `-x` completes client names and identifiers. After `-g`
it completes groups. For example, try `snapvol -H stereo volume 40 -c`
followed by a space and Tab. These lookups query the selected Snapserver
each time and time out after one second. Completing subcommands and flags
does not require a server.
