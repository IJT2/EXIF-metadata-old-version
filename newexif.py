import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ExifTags
from PIL.ExifTags import GPSTAGS

# -----------------------------
# Helper functions
# -----------------------------

def convert_decimal_degrees(degree, minutes, seconds, direction):
    decimal_degrees = degree + minutes / 60 + seconds / 3600
    if direction in ["S", "W"]:
        decimal_degrees *= -1
    return decimal_degrees

def create_google_maps_url(gps_coords):
    lat = convert_decimal_degrees(
        float(gps_coords["lat"][0]),
        float(gps_coords["lat"][1]),
        float(gps_coords["lat"][2]),
        gps_coords["lat_ref"]
    )
    lon = convert_decimal_degrees(
        float(gps_coords["lon"][0]),
        float(gps_coords["lon"][1]),
        float(gps_coords["lon"][2]),
        gps_coords["lon_ref"]
    )
    return f"https://maps.google.com/?q={lat},{lon}"

# -----------------------------
# Main EXIF extraction function
# -----------------------------

def open_image():
    path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.tiff *.heic *.webp")]
    )
    if not path:
        return

    try:
        img = Image.open(path)
        exif = img._getexif()
    except:
        messagebox.showerror("Error", "Could not open image or unsupported format.")
        return

    output.delete("1.0", tk.END)

    if not exif:
        output.insert(tk.END, "No EXIF data found.")
        return

    gps_coords = {}

    for tag, value in exif.items():
        tag_name = ExifTags.TAGS.get(tag, tag)

        if tag_name == "GPSInfo":
            output.insert(tk.END, "\n--- GPS Data ---\n")
            for key, val in value.items():
                readable = GPSTAGS.get(key, key)
                output.insert(tk.END, f"{readable}: {val}\n")

                if readable == "GPSLatitude":
                    gps_coords["lat"] = val
                elif readable == "GPSLongitude":
                    gps_coords["lon"] = val
                elif readable == "GPSLatitudeRef":
                    gps_coords["lat_ref"] = val
                elif readable == "GPSLongitudeRef":
                    gps_coords["lon_ref"] = val

        else:
            output.insert(tk.END, f"{tag_name}: {value}\n")

    if gps_coords:
        maps_url = create_google_maps_url(gps_coords)
        output.insert(tk.END, f"\nGoogle Maps Link:\n{maps_url}\n")

# -----------------------------
# GUI Setup
# -----------------------------

root = tk.Tk()
root.title("EXIF Viewer")

btn = tk.Button(root, text="Select Image", command=open_image)
btn.pack(pady=10)

output = tk.Text(root, width=90, height=30)
output.pack()

root.mainloop()
