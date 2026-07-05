#!C:/Users/alena/automate_scripts/venv/Scripts/python
import yt_dlp
import click
import os

@click.command()
@click.option('--url', default=None, help='Download from <url>')
@click.option('--dir', default='C:/Users/alena/Downloads', help='Download into <dir>')
def download_video( url, dir='C:/Users/alena/Downloads'):
    if not url:
        url = input("Please specify the URL: ")
    url=url.split(',')
    # if not dir:
    #     dir = input("Please specify the the path where load the video (type `.` if you want it to be loaded it the current directory): ")
    if not os.path.exists(dir):
        try:
            os.makedirs(dir)
        except Exception:
            click.echo('The specifyed directory does not exist and cannot be created. Download to the current directory.\n\n')
            dir='.'
    # Options for yt-dlp
    ydl_opts = {
        'format': '243+250',  # Download 360p video and 128kbps audio
        'outtmpl': os.path.join(dir, '%(title)s.%(ext)s'),  # Set filename to video title
        'noplaylist': True,  # Download single video if URL is part of a playlist
        'quiet': False,  # Show download progress in the console
        'ignoreerrors': True,  # Continue even if an error is encountered
        'no_warnings': True,  # Suppress warnings
    }
    print(f"Downloading to {dir}...")
    try:
        # Use yt-dlp to download the video
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download(url)
        print("Download completed successfully.")
        click.pause()
    except Exception as e:
        print(f"An error occurred: {e}")
        click.pause()

# if __name__ == '__main__':
#     download_video()