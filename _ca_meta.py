import zipfile

z = zipfile.ZipFile(r"D:\555\household-spend\_probe\ca.zip")
with z.open("11100222_MetaData.csv") as fh:
    text = fh.read(2500).decode("utf-8-sig", errors="replace")
print(text[:2000])
