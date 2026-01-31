#!/usr/bin/env python3
"""
Convert test_members.csv format to the format expected by main.py
"""

import csv
import os

def convert_csv(input_path: str, output_path: str):
    """
    Convert from format:
        Member Name,Member ID,Role,Head Role,Head Name,Head Member ID,Area,Service
        "DAJAO, ARNOLD",IM-2019-271148,MEMBER,HH,"BELTRAN, RAYMUND",IM-2023-425093,Florida Central B2-Test,SFC-Test
    
    To format:
        first_name,last_name,member_id,photo_path,qr_data,middle_name,suffix,role,head_role,head_name,head_member_id,area,service
        Arnold,Dajao,IM-2019-271148,photos/IM-2019-271148.jpg,IM-2019-271148,,,MEMBER,HH,"BELTRAN, RAYMUND",IM-2023-425093,Florida Central B2-Test,SFC-Test
    """
    
    with open(input_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    
    output_rows = []
    for row in rows:
        # Parse "LAST, FIRST" or "LAST, FIRST MIDDLE" format
        member_name = row['Member Name'].strip()
        if ',' in member_name:
            parts = member_name.split(',', 1)
            last_name = parts[0].strip()
            first_parts = parts[1].strip().split()
            first_name = first_parts[0] if first_parts else ""
            middle_name = ' '.join(first_parts[1:]) if len(first_parts) > 1 else ""
        else:
            # Single name, assume it's first name
            first_name = member_name
            last_name = ""
            middle_name = ""
        
        member_id = row['Member ID'].strip()
        
        # Determine photo path based on member_id
        # Check for .jpg first, then .png
        photo_jpg = f"photos/{member_id}.jpg"
        photo_png = f"photos/{member_id}.png"
        
        # Check in assets folder
        assets_dir = "assets"
        if os.path.exists(os.path.join(assets_dir, photo_jpg)):
            photo_path = photo_jpg
        elif os.path.exists(os.path.join(assets_dir, photo_png)):
            photo_path = photo_png
        else:
            photo_path = photo_jpg  # default to jpg even if not found
        
        output_row = {
            'first_name': first_name.title(),
            'last_name': last_name.title(),
            'member_id': member_id,
            'photo_path': photo_path,
            'qr_data': member_id,
            'middle_name': middle_name.title() if middle_name else '',
            'suffix': '',
            'role': row.get('Role', '').strip(),
            'head_role': row.get('Head Role', '').strip(),
            'head_name': row.get('Head Name', '').strip(),
            'head_member_id': row.get('Head Member ID', '').strip(),
            'area': row.get('Area', '').strip(),
            'service': row.get('Service', '').strip(),
        }
        output_rows.append(output_row)
    
    # Write output CSV
    fieldnames = ['first_name', 'last_name', 'member_id', 'photo_path', 'qr_data', 
                  'middle_name', 'suffix', 'role', 'head_role', 'head_name', 
                  'head_member_id', 'area', 'service']
    
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)
    
    print(f"Converted {len(output_rows)} rows from {input_path} to {output_path}")

if __name__ == "__main__":
    input_csv = "assets/csv/test_members.csv"
    output_csv = "assets/csv/members_with_details.csv"
    convert_csv(input_csv, output_csv)
