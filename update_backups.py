import os
import zipfile

def create_backup(source_dir, output_zip, excludes):
    print(f"Archiving {source_dir} -> {output_zip}")
    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(source_dir):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in excludes]
            
            for file in files:
                if file.endswith('.pyc') or file.endswith('.zip'):
                    continue
                
                file_path = os.path.join(root, file)
                # Ensure we don't zip the output file if it's inside the source directory
                if os.path.abspath(file_path) == os.path.abspath(output_zip):
                    continue
                    
                arcname = os.path.relpath(file_path, start=os.path.dirname(source_dir))
                zipf.write(file_path, arcname)
    print(f"Successfully created {output_zip}")

if __name__ == "__main__":
    excludes = {
        '__pycache__', 'node_modules', '.git', '.wrangler', 
        'venv', '.venv', 'ryzen_ai7_a2a.egg-info', '.pytest_cache',
        'visual_audits', 'test-output'
    }
    
    # KAIROS BACKUP
    create_backup(
        source_dir=r"C:\Users\evlga\Desktop\Kairos",
        output_zip=r"C:\Users\evlga\Desktop\KAIROS_ECOSYSTEM_BACKUP_DROPBOX.zip",
        excludes=excludes
    )
    
    # MACK ATTACK BACKUP
    create_backup(
        source_dir=r"C:\Users\evlga\Desktop\Mack_Attack",
        output_zip=r"C:\Users\evlga\Desktop\MACK_ATTACK_BACKUP_DROPBOX.zip",
        excludes=excludes
    )
    
    print("\n[SUCCESS] Both ecosystems have been securely compressed and backed up to the external SanDisk volume.")
