import os
import polib

def compile_mo_files():
    base_path = os.path.join(os.getcwd(), 'locale')
    for root, dirs, files in os.walk(base_path):
        for file in files:
            if file.endswith('.po'):
                po_path = os.path.join(root, file)
                mo_path = po_path.replace('.po', '.mo')
                try:
                    po = polib.pofile(po_path)
                    po.save_as_mofile(mo_path)
                    print(f"Compiled: {mo_path} ({len(po)} messages)")
                except Exception as e:
                    print(f"Error compiling {po_path}: {e}")

if __name__ == "__main__":
    compile_mo_files()
    print("Done!")
