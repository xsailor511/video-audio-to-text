import argparse
import os
import json

def main():
    parser = argparse.ArgumentParser(description='Parse JSON files to text format')
    parser.add_argument('--json_dir', type=str, required=True, help='Directory containing JSON files')
    args = parser.parse_args()
    
    json_dir = args.json_dir
    text_dir = os.path.join(json_dir, 'text')
    
    if not os.path.exists(json_dir):
        print(f"Error: Directory does not exist: {json_dir}")
        return
    
    if not os.path.exists(text_dir):
        os.makedirs(text_dir)
        print(f"Created directory: {text_dir}")
    
    print(f"Processing JSON files in: {json_dir}")
    print(f"Output directory: {text_dir}")
    print()
    
    json_files = [f for f in os.listdir(json_dir) if f.lower().endswith('.json')]
    
    if len(json_files) == 0:
        print("No JSON files found in the directory.")
        return
    
    print(f"Found {len(json_files)} JSON file(s)")
    print()
    
    count = 0
    for json_file in json_files:
        json_path = os.path.join(json_dir, json_file)
        txt_file = os.path.splitext(json_file)[0] + '.txt'
        txt_path = os.path.join(text_dir, txt_file)
        
        print(f"Processing: {json_file}")
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Get the text of all
            text_all = data.get('text', '')
            
            # Get segments
            segments = data.get('segments', [])
            segment_texts = [seg.get('text', '') for seg in segments]
            
            # Build output content
            output_lines = []
            output_lines.append("text of all:")
            output_lines.append(text_all)
            output_lines.append("segments:")
            output_lines.extend(segment_texts)
            
            # Write to txt file
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(output_lines))
            
            print(f"Success: {txt_file}")
            count += 1
        except Exception as e:
            print(f"Failed: {json_file} - {str(e)}")
        
        print()
    
    print(f"Conversion completed. Total files processed: {count}")

if __name__ == "__main__":
    main()
