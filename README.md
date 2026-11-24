# Garmin Connect FIT File Uploader

[![Badge: Linux](https://img.shields.io/badge/Linux-FCC624.svg?logo=linux&logoColor=black)](#readme)
[![Badge: macOS](https://img.shields.io/badge/macOS-000000.svg?logo=apple&logoColor=white)](#readme)
[![Badge: Windows](https://img.shields.io/badge/Windows-008080.svg?logoColor=white)](#readme)
[![Badge: Python](https://img.shields.io/badge/Python-3670A0?logo=python&logoColor=ffdd54)](#readme)
[![Badge: Vibe coded with OpenCode](https://img.shields.io/badge/Vibe%20coded%20with-OpenCode-000000.svg)](https://opencode.ai)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)


A simple Python application to sync a folder with FIT files to Garmin Connect, uploading only new files.

## Features

- **FIT File Upload**: Upload FIT activity files to Garmin Connect
- **2FA Support**: Supports accounts with Two-Factor Authentication enabled
- **Token Storage**: Automatically stores and reuses authentication tokens (no re-authentication on subsequent runs)
- **Incremental Sync**: Tracks uploaded files and only uploads new ones
- **State Persistence**: Saves upload history in a JSON state file
- **Error Handling**: Graceful error handling and informative messages
- **Secure Password Input**: Prompts for password securely via stdin
- **Easy Configuration**: Command-line interface with required parameters

## Setup

### Prerequisites

- Python 3.7+
- pip

### Installation

1. Clone this repository:
```bash
git clone "https://github.com/Cyclenerd/garminconnect-upload.git"
cd "garminconnect-upload"
```

2. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

```bash
python uploader.py --folder <path_to_fit_files> --email <garmin_email> [--password <password>]
```

Or using environment variables:

```bash
export GARMIN_EMAIL=user@example.com
export GARMIN_PASSWORD=mypassword
python uploader.py --folder <path_to_fit_files>
```

### Options

- `-f, --folder`: Path to folder containing FIT files (required)
- `-e, --email`: Garmin Connect email address (env: `GARMIN_EMAIL`)
- `-p, --password`: Garmin Connect password (env: `GARMIN_PASSWORD`, optional - if not provided, will prompt securely)
- `-t, --tokenstore`: Token store location (default: `~/.garminconnect/garmin_tokens.json`)

### Examples

```bash
# Using CLI parameters (prompts for password if no token)
python uploader.py --folder ./activities --email user@example.com

# Provide password directly via CLI
python uploader.py --folder ./activities --email user@example.com --password mypassword

# Using environment variables
export GARMIN_EMAIL=user@example.com
python uploader.py --folder ./activities

# Using both env variables (non-interactive)
export GARMIN_EMAIL=user@example.com
export GARMIN_PASSWORD=mypassword
python uploader.py --folder ./activities

# With custom token store
python uploader.py -f ./fit_files -e user@example.com -t /custom/token/path.json
```

## 2FA (Two-Factor Authentication) Support

If your Garmin Connect account has 2FA enabled:

1. Run the uploader normally:
   ```bash
   python uploader.py --folder ./activities --email user@example.com
   ```

2. When prompted, enter your password

3. The script will prompt you for your MFA code when 2FA is detected:
   ```
   Enter your Garmin Connect MFA code: 123456
   ```

4. Enter the code from your authenticator app or SMS

The login will complete, your tokens will be saved, and your files will be uploaded!

## Token Storage

The uploader automatically stores authentication tokens in `~/.garminconnect/garmin_tokens.json` after the first successful login. This means:

- **First Run**: You'll need to provide your password and authenticate normally
- **Subsequent Runs**: The stored tokens are automatically used, so you don't need to re-authenticate
- **Token Expiry**: Tokens are automatically refreshed when needed

If you want to force a fresh login (e.g., if you changed your password), simply delete the token file and run again.

## How It Works

1. **Scan Folder**: The script scans the specified folder for `.fit` files
2. **Check State**: Compares files against the state file to identify new files
3. **Authenticate**: Logs into Garmin Connect with provided credentials
   - If 2FA is enabled, prompts for MFA code
4. **Upload**: Uploads only new FIT files to Garmin Connect
5. **Save State**: Records uploaded files in the state file for future runs

## State and Token Files

### State File

The uploader maintains a `.garmin_upload_state.json` file in the upload folder that tracks uploaded files:

```json
{
  "uploaded_files": {
    "activity1.fit": true,
    "activity2.fit": true
  }
}
```

Each filename is simply tracked as a key. Once a file is uploaded, it won't be uploaded again. Each folder has its own independent state file, allowing you to sync multiple folders without interference.

### Token File

Authentication tokens are stored in `~/.garminconnect/garmin_tokens.json` after the first successful login. This is managed automatically by the library and allows subsequent runs to work without re-authentication.

## Notes

- **Password Security**: Password prompts are hidden from terminal history when using the secure prompt (default)
- **Token Storage**: Tokens are stored securely in `~/.garminconnect/garmin_tokens.json` and reused automatically
- **State File Location**: Each upload folder has its own `.garmin_upload_state.json` file, enabling independent synchronization of multiple folders
- **File Tracking**: Files are tracked by filename only - once uploaded, they won't be uploaded again even if modified
- **Token Rotation**: Tokens are automatically refreshed when needed; for password changes, delete the token file and run again
- For production use with automation, consider using environment variables or secure credential storage

## Troubleshooting

### "Failed to authenticate with Garmin Connect"

- Verify your email and password are correct
- Check your Garmin Connect account is active
- For 2FA accounts, ensure you enter the MFA code when prompted

### "MFA code prompt not appearing"

- Ensure your account has 2FA enabled in Garmin Connect settings
- Check that you're running the script interactively (not in a script without TTY)

### "No FIT files found"

- Ensure your folder path is correct
- Verify the files have `.fit` extension (case-sensitive)

## References

- [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) - Library used for Garmin Connect API
- [FIT File Format](https://developer.garmin.com/fit/overview/) - Garmin FIT SDK

## License

This project is licensed under the **GNU Affero General Public License v3 (AGPL-3.0)**.

See [LICENSE](LICENSE) file for details.
