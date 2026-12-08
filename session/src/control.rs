//! Control socket: how the home screen and top bar talk to the session.
//!
//! `$XDG_RUNTIME_DIR/altru-session.sock`, one command per connection:
//! `home`, `focus N`, `close N`, `split`, or `watch`, which keeps the connection open and
//! gets one line each time the windows change. Only this user can reach the folder.
//!
//! A line is tab-separated: `home|apps|full`, `one|split`, the active window's
//! position (or `-`), then `app id` and `title` for each window.

use std::{
    io::{Read, Write},
    os::unix::net::{UnixListener, UnixStream},
    path::PathBuf,
    time::Duration,
};

use smithay::reexports::calloop::{EventLoop, Interest, Mode, PostAction, generic::Generic};

use crate::{AltruSession, CalloopData, shortcuts::Action};

/// Longest wait for a command: a stuck client must not freeze the screen.
const PATIENCE: Duration = Duration::from_millis(30);

fn path() -> Option<PathBuf> {
    Some(PathBuf::from(std::env::var_os("XDG_RUNTIME_DIR")?).join("altru-session.sock"))
}

/// Keep one line one line: no tabs or line breaks from window titles.
pub fn clean(text: &str) -> String {
    text.chars()
        .map(|c| if c.is_control() { ' ' } else { c })
        .take(120)
        .collect()
}

#[derive(Debug, PartialEq, Eq)]
pub enum Command {
    Run(Action),
    Focus(usize),
    Close(usize),
    Watch,
}

pub fn parse(line: &str) -> Option<Command> {
    let mut words = line.split_whitespace();
    let command = match (words.next()?, words.next()) {
        ("home", None) => Command::Run(Action::Home),
        ("split", None) => Command::Run(Action::ToggleSplit),
        ("watch", None) => Command::Watch,
        ("focus", Some(n)) => Command::Focus(n.parse().ok()?),
        ("close", Some(n)) => Command::Close(n.parse().ok()?),
        _ => return None,
    };
    words.next().is_none().then_some(command)
}

pub fn listen(event_loop: &mut EventLoop<'static, CalloopData>) -> std::io::Result<()> {
    let Some(path) = path() else { return Ok(()) };
    let _ = std::fs::remove_file(&path);
    let listener = UnixListener::bind(&path)?;
    listener.set_nonblocking(true)?;
    event_loop
        .handle()
        .insert_source(
            Generic::new(listener, Interest::READ, Mode::Level),
            |_, listener, state| {
                while let Ok((stream, _)) = listener.accept() {
                    state.control(stream);
                }
                Ok(PostAction::Continue)
            },
        )
        .map_err(|e| std::io::Error::other(e.to_string()))?;
    Ok(())
}

impl AltruSession {
    fn control(&mut self, mut stream: UnixStream) {
        let _ = stream.set_nonblocking(false);
        let _ = stream.set_read_timeout(Some(PATIENCE));
        let mut buffer = [0u8; 64];
        let Ok(length) = stream.read(&mut buffer) else {
            return;
        };
        match parse(&String::from_utf8_lossy(&buffer[..length])) {
            Some(Command::Run(action)) => self.run_action(action),
            Some(Command::Focus(index)) => self.focus_index(index),
            Some(Command::Close(index)) => self.close_index(index),
            Some(Command::Watch) => {
                let _ = stream.set_nonblocking(true);
                self.watchers.push(stream);
                self.windows_changed = true;
            }
            None => {}
        }
    }

    /// Tell the bar what is open, if that changed since the last time.
    pub fn report_windows(&mut self) {
        if !std::mem::take(&mut self.windows_changed) || self.watchers.is_empty() {
            return;
        }
        let line = self.windows_line();
        self.watchers
            .retain_mut(|stream| stream.write_all(line.as_bytes()).is_ok());
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn commands() {
        assert_eq!(parse("home\n"), Some(Command::Run(Action::Home)));
        assert_eq!(parse("focus 2"), Some(Command::Focus(2)));
        assert_eq!(parse("close 0"), Some(Command::Close(0)));
        assert_eq!(parse("watch"), Some(Command::Watch));
        for bad in [
            "",
            "focus",
            "focus x",
            "focus -1",
            "home now",
            "run foot",
            "focus 1 2",
        ] {
            assert_eq!(parse(bad), None, "{bad:?}");
        }
    }

    #[test]
    fn titles_stay_on_one_line() {
        assert_eq!(clean("a\tb\nc"), "a b c");
        assert_eq!(clean(&"x".repeat(500)).len(), 120);
    }
}
