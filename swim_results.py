#!/usr/bin/env python3
"""
Swimming Gala Results Processor
Processes .res files and generates HTML output with A/B grade classifications
"""

import re
import sys
from typing import Dict, List, Tuple, Optional

# Cut-off times embedded (in seconds for easier comparison)
# Format: {event: {gender: {age: (a_grade_seconds, b_grade_seconds)}}}
CUTOFF_TIMES_2025 = {  # 29th Sprint (kept for reference, not used)
    "50m Freestyle": {
        "Boys": {
            10: (32.00, 39.70),
            11: (30.60, 37.80),
            12: (29.60, 34.40),
            13: (28.00, 33.10),
            14: (26.50, 31.50),
            15: (24.10, 29.00),
            16: (24.10, 29.00),
            17: (23.00, 27.90),
        },
        "Girls": {
            10: (32.60, 41.00),
            11: (31.60, 37.00),
            12: (30.60, 34.50),
            13: (28.60, 33.60),
            14: (28.00, 32.50),
            15: (26.50, 31.10),
            16: (26.50, 31.10),
            17: (25.00, 30.80),
        }
    },
    "100m Freestyle": {
        "Boys": {
            10: (74.60, 88.00),
            11: (69.60, 86.00),
            12: (66.20, 78.20),
            13: (62.30, 70.40),
            14: (58.00, 65.20),
            15: (54.50, 64.50),
            16: (54.50, 64.50),
            17: (52.00, 61.70),
        },
        "Girls": {
            10: (74.50, 88.00),
            11: (67.50, 82.60),
            12: (66.50, 78.20),
            13: (64.00, 75.80),
            14: (62.60, 73.90),
            15: (59.50, 69.90),
            16: (59.50, 69.90),
            17: (57.00, 68.00),
        }
    },
    "50m Breaststroke": {
        "Boys": {
            10: (43.60, 56.50),
            11: (40.60, 51.10),
            12: (37.90, 47.00),
            13: (34.90, 41.00),
            14: (33.50, 39.90),
            15: (30.50, 38.60),
            16: (30.50, 38.60),
            17: (29.20, 37.00),
        },
        "Girls": {
            10: (43.50, 55.70),
            11: (41.50, 48.70),
            12: (39.00, 45.60),
            13: (37.70, 44.80),
            14: (36.00, 43.20),
            15: (34.00, 42.00),
            16: (34.00, 42.00),
            17: (33.00, 41.10),
        }
    },
    "100m Breaststroke": {
        "Boys": {
            10: (95.80, 118.80),
            11: (89.80, 110.20),
            12: (83.60, 103.00),
            13: (78.00, 91.50),
            14: (73.20, 84.20),
            15: (65.20, 86.50),
            16: (65.20, 86.50),
            17: (63.10, 84.00),
        },
        "Girls": {
            10: (95.50, 110.80),
            11: (87.50, 103.80),
            12: (83.90, 96.60),
            13: (81.50, 93.20),
            14: (79.10, 88.90),
            15: (74.00, 86.50),
            16: (74.00, 86.50),
            17: (72.10, 84.00),
        }
    },
    "50m Butterfly": {
        "Boys": {
            10: (36.50, 46.50),
            11: (34.50, 47.80),
            12: (33.50, 41.50),
            13: (30.50, 38.20),
            14: (28.20, 34.90),
            15: (26.90, 32.20),
            16: (26.90, 32.20),
            17: (25.00, 31.00),
        },
        "Girls": {
            10: (36.00, 50.60),
            11: (33.70, 43.70),
            12: (33.00, 39.50),
            13: (32.40, 37.60),
            14: (31.60, 36.40),
            15: (29.00, 35.60),
            16: (29.00, 35.60),
            17: (27.50, 34.50),
        }
    },
    "100m Butterfly": {
        "Boys": {
            10: (82.60, 110.00),
            11: (80.60, 99.80),
            12: (76.60, 87.60),
            13: (70.00, 76.40),
            14: (65.50, 73.20),
            15: (59.90, 73.10),
            16: (59.90, 73.10),
            17: (56.50, 69.40),
        },
        "Girls": {
            10: (79.50, 109.00),
            11: (76.70, 92.20),
            12: (75.70, 84.80),
            13: (73.30, 79.00),
            14: (70.70, 75.00),
            15: (66.00, 74.00),
            16: (66.00, 74.00),
            17: (64.00, 72.80),
        }
    },
    "50m Backstroke": {
        "Boys": {
            10: (38.20, 48.30),
            11: (36.20, 45.80),
            12: (35.20, 42.50),
            13: (32.40, 39.00),
            14: (30.20, 36.20),
            15: (28.50, 35.00),
            16: (28.50, 35.00),
            17: (26.20, 33.80),
        },
        "Girls": {
            10: (37.80, 50.00),
            11: (35.80, 44.60),
            12: (35.00, 41.50),
            13: (34.60, 38.60),
            14: (33.90, 37.80),
            15: (30.30, 36.50),
            16: (30.30, 36.50),
            17: (29.80, 36.00),
        }
    },
    "100m Backstroke": {
        "Boys": {
            10: (81.20, 102.40),
            11: (78.20, 96.60),
            12: (75.60, 90.90),
            13: (70.20, 83.00),
            14: (66.00, 79.80),
            15: (60.00, 76.40),
            16: (60.00, 76.40),
            17: (57.20, 73.90),
        },
        "Girls": {
            10: (80.00, 104.00),
            11: (77.00, 94.00),
            12: (75.00, 88.40),
            13: (71.20, 85.80),
            14: (69.40, 83.20),
            15: (67.00, 78.20),
            16: (67.00, 78.20),
            17: (65.10, 76.10),
        }
    },
    "200m IM": {
        "Boys": {
            10: (175.60, 222.00),
            11: (171.20, 212.00),
            12: (165.60, 195.80),
            13: (154.00, 175.20),
            14: (145.20, 162.00),
            15: (138.50, 158.20),
            16: (138.50, 158.20),
            17: (135.00, 154.80),
        },
        "Girls": {
            10: (171.00, 215.00),
            11: (166.00, 197.40),
            12: (162.00, 190.20),
            13: (155.00, 180.50),
            14: (152.60, 175.60),
            15: (147.00, 170.50),
            16: (147.00, 170.50),
            17: (144.50, 167.80),
        }
    }
}

# ---------------------------------------------------------------------------
# 30th Annual Christmas Sprint cut-off times (in seconds)
# Each list has 7 values, in this column order:
#   10yrs, 11yrs, 12yrs, 13yrs, 14yrs, 15/16yrs, 17yrs/Over
# ---------------------------------------------------------------------------
BOYS_A = {
    "50m Freestyle":     [32.00, 30.60, 29.20, 27.00, 25.30, 23.30, 22.50],
    "100m Freestyle":    [70.70, 67.30, 63.60, 58.00, 56.50, 53.30, 50.00],
    "50m Breaststroke":  [44.20, 39.20, 36.80, 34.80, 32.50, 29.00, 28.00],
    "100m Breaststroke": [94.70, 87.40, 81.70, 75.00, 72.00, 66.00, 62.00],
    "50m Butterfly":     [36.50, 34.50, 32.60, 30.00, 28.00, 25.50, 24.00],
    "100m Butterfly":    [81.10, 76.90, 70.80, 66.50, 63.00, 58.50, 55.00],
    "50m Backstroke":    [39.40, 35.80, 34.00, 32.00, 30.00, 27.50, 25.00],
    "100m Backstroke":   [80.70, 76.40, 72.70, 67.00, 64.50, 58.20, 56.50],
    "200m IM":           [168.50, 162.50, 155.50, 145.00, 139.50, 132.40, 128.30],
}

BOYS_B = {
    "50m Freestyle":     [39.70, 37.80, 34.40, 33.10, 31.50, 29.00, 27.90],
    "100m Freestyle":    [88.00, 86.00, 78.20, 70.40, 65.20, 64.50, 61.70],
    "50m Breaststroke":  [56.50, 51.10, 47.00, 41.00, 39.90, 38.60, 37.00],
    "100m Breaststroke": [118.80, 110.20, 103.00, 91.50, 84.20, 86.50, 84.00],
    "50m Butterfly":     [46.50, 47.80, 41.50, 38.20, 34.90, 32.20, 31.00],
    "100m Butterfly":    [110.00, 99.80, 87.60, 76.40, 73.20, 73.10, 69.40],
    "50m Backstroke":    [48.30, 45.80, 42.50, 39.00, 36.20, 35.00, 33.80],
    "100m Backstroke":   [102.40, 96.60, 90.90, 83.00, 79.80, 76.40, 73.90],
    "200m IM":           [222.00, 212.00, 195.80, 175.20, 162.00, 158.20, 154.80],
}

GIRLS_A = {
    "50m Freestyle":     [32.60, 31.30, 30.00, 28.50, 26.50, 26.00, 25.00],
    "100m Freestyle":    [73.20, 67.40, 65.30, 63.10, 61.00, 58.50, 56.50],
    "50m Breaststroke":  [43.10, 40.20, 37.70, 36.40, 35.30, 33.30, 32.00],
    "100m Breaststroke": [94.70, 86.00, 83.40, 78.50, 74.40, 72.00, 69.50],
    "50m Butterfly":     [36.50, 35.40, 32.90, 30.50, 28.40, 28.00, 26.20],
    "100m Butterfly":    [79.50, 76.70, 72.70, 68.00, 64.20, 63.20, 62.50],
    "50m Backstroke":    [37.80, 35.80, 34.00, 32.30, 31.00, 30.30, 29.50],
    "100m Backstroke":   [80.00, 77.00, 73.90, 71.70, 69.00, 67.00, 63.50],
    "200m IM":           [168.00, 162.50, 156.40, 151.80, 147.10, 142.60, 138.15],
}

GIRLS_B = {
    "50m Freestyle":     [41.00, 37.00, 34.50, 33.60, 32.50, 31.10, 30.80],
    "100m Freestyle":    [88.00, 82.60, 78.20, 75.80, 73.90, 69.90, 68.00],
    "50m Breaststroke":  [55.70, 48.70, 45.60, 44.80, 43.20, 42.00, 41.10],
    "100m Breaststroke": [110.80, 103.80, 96.60, 93.20, 88.90, 86.50, 84.00],
    "50m Butterfly":     [50.60, 43.70, 39.50, 37.60, 36.40, 35.60, 34.50],
    "100m Butterfly":    [109.00, 92.20, 84.80, 79.00, 75.00, 74.00, 72.80],
    "50m Backstroke":    [50.00, 44.60, 41.50, 38.60, 37.80, 36.50, 36.00],
    "100m Backstroke":   [104.00, 94.00, 88.40, 85.80, 83.20, 78.20, 76.10],
    "200m IM":           [215.00, 197.40, 190.20, 180.50, 175.60, 170.50, 167.80],
}


def _by_age(values):
    """Turn the 7 column values into {age: seconds}; 15/16 column covers both 15 and 16."""
    ages = [10, 11, 12, 13, 14, 15, 16, 17]
    vals = values[:6] + [values[5], values[6]]
    return dict(zip(ages, vals))


# Final lookup used by the program: CUTOFF_TIMES[event][gender][age] = (A-grade, B-grade)
CUTOFF_TIMES = {}
for _event in BOYS_A:
    CUTOFF_TIMES[_event] = {}
    for _gender, _a_table, _b_table in (("Boys", BOYS_A, BOYS_B), ("Girls", GIRLS_A, GIRLS_B)):
        _a = _by_age(_a_table[_event])
        _b = _by_age(_b_table[_event])
        CUTOFF_TIMES[_event][_gender] = {age: (_a[age], _b[age]) for age in _a}


def time_to_seconds(time_str: str) -> Optional[float]:
    """Convert time string (MM:SS.ss or SS.ss) to seconds"""
    if not time_str or time_str.startswith('DQ') or time_str == 'DNS' or time_str == 'DNF':
        return None
    
    time_str = time_str.strip()
    
    # Check for M:SS.ss format
    if ':' in time_str:
        parts = time_str.split(':')
        minutes = int(parts[0])
        seconds = float(parts[1])
        return minutes * 60 + seconds
    else:
        # Just seconds
        return float(time_str)

def parse_res_file(filename: str) -> Dict:
    """Parse the .res file and extract event information"""
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract event name
    event_match = re.search(r'EVENT \d+ (.*)', content)
    if not event_match:
        raise ValueError("Could not find event name")
    
    event_line = event_match.group(1).strip()
    
    # Parse event details (e.g., "Open/Male 100m Freestyle")
    gender = None
    if 'Male' in event_line or 'Boys' in event_line:
        gender = 'Boys'
    elif 'Female' in event_line or 'Girls' in event_line:
        gender = 'Girls'
    
    # Extract stroke/distance
    event_name = None
    for key in CUTOFF_TIMES.keys():
        if key.lower() in event_line.lower():
            event_name = key
            break
    
    if not event_name:
        raise ValueError(f"Could not identify event type from: {event_line}")
    
    # Parse age groups and results
    age_groups = {}
    current_age = None
    
    lines = content.split('\n')
    for line in lines:
        # Check for "15/16 Yrs Age Group" specifically
        if '15/16 Yrs Age Group' in line:
            current_age = 15  # Use 15 as key for 15/16 group
            age_groups[15] = []
            continue
        
        # Check for "17 Yrs/Over Age Group"
        if '17 Yrs/Over Age Group' in line:
            current_age = 17  # Use 17 as key for 17+ group
            age_groups[17] = []
            continue
        
        # Check for older format "15 Yrs/Over Age Group" (from previous files)
        if '15 Yrs/Over Age Group' in line:
            current_age = 'over15'  # Special marker for old format
            if 'over15' not in age_groups:
                age_groups['over15'] = []
            continue
        
        # Check for regular age group header
        age_match = re.match(r'(\d+)\s+Yrs Age Group', line)
        if age_match:
            current_age = int(age_match.group(1))
            age_groups[current_age] = []
            continue
        
        # Parse result line
        if current_age is not None and line.strip():
            # Look for lines with place, name, age, club, time
            # Standard format: "1.  Name  Age  Club  Time"
            result_match = re.match(r'\s*(\d+)\.\s+([A-Z][^\t]+)\s+(\d+)\s+([^\t]+)\s+([^\t]+)', line)
            if result_match:
                place = result_match.group(1).strip()
                name = result_match.group(2).strip()
                aad = int(result_match.group(3))
                club = result_match.group(4).strip()
                time_str = result_match.group(5).strip()
                
                # Handle DQ/DNS/DNC cases
                if 'DQ' in time_str or 'DNS' in time_str or 'DNC' in time_str:
                    time_seconds = None
                    dq_code = time_str.split()[0]  # Get DQ/DNS/DNC code
                else:
                    time_seconds = time_to_seconds(time_str)
                    dq_code = None
                
                swimmer_data = {
                    'name': name,
                    'age': aad,
                    'club': club,
                    'time_str': time_str if not dq_code else dq_code,
                    'time_seconds': time_seconds,
                    'dq_code': dq_code
                }
                
                # If this is from the old "15 Yrs/Over" format, redistribute by actual age
                if current_age == 'over15':
                    if aad >= 17:
                        if 17 not in age_groups:
                            age_groups[17] = []
                        age_groups[17].append(swimmer_data)
                    else:  # 15 or 16
                        if 15 not in age_groups:
                            age_groups[15] = []
                        age_groups[15].append(swimmer_data)
                else:
                    age_groups[current_age].append(swimmer_data)
                continue
            
            # Also try to match DQ/DNS/DNC lines without place numbers (format: " 	Name	Age	Club	DQ...")
            dq_match = re.match(r'\s+([A-Z][^\t]+)\s+(\d+)\s+([^\t]+)\s+(DQ|DNS|DNC)[^\t]*', line)
            if dq_match:
                name = dq_match.group(1).strip()
                aad = int(dq_match.group(2))
                club = dq_match.group(3).strip()
                dq_code = dq_match.group(4).strip()
                
                # Get full DQ code if there's more info
                full_match = re.search(r'(DQ[^\t]*|DNS|DNC)', line)
                if full_match:
                    dq_code = full_match.group(1).strip()
                
                swimmer_data = {
                    'name': name,
                    'age': aad,
                    'club': club,
                    'time_str': dq_code,
                    'time_seconds': None,
                    'dq_code': dq_code
                }
                
                # If this is from the old "15 Yrs/Over" format, redistribute by actual age
                if current_age == 'over15':
                    if aad >= 17:
                        if 17 not in age_groups:
                            age_groups[17] = []
                        age_groups[17].append(swimmer_data)
                    else:  # 15 or 16
                        if 15 not in age_groups:
                            age_groups[15] = []
                        age_groups[15].append(swimmer_data)
                else:
                    age_groups[current_age].append(swimmer_data)
    
    # Remove the temporary 'over15' key if it exists
    if 'over15' in age_groups:
        del age_groups['over15']
    
    return {
        'event_name': event_name,
        'event_line': event_line,
        'gender': gender,
        'age_groups': age_groups
    }

def classify_swimmers(event_data: Dict) -> Dict:
    """Classify swimmers into Speeding, A-grade, and B-grade"""
    event_name = event_data['event_name']
    gender = event_data['gender']
    age_groups = event_data['age_groups']
    
    classified = {}
    
    for age, swimmers in age_groups.items():
        classified[age] = {
            'speeding': [],
            'a_grade': [],
            'b_grade': [],
            'ungraded': [],  # For 9 year olds
            'dq': []  # For DQ/DNS/DNC swimmers
        }
        
        # 9 year olds have no grading (N/A cutoffs)
        if age == 9:
            # Separate valid times from DQ entries
            for swimmer in swimmers:
                if swimmer['dq_code']:
                    classified[age]['dq'].append(swimmer)
                else:
                    classified[age]['ungraded'].append(swimmer)
            continue
        
        # Get cutoff times for this age
        cutoffs = None
        if gender in CUTOFF_TIMES.get(event_name, {}):
            # For 15+ use age 15, for 17+ use 17
            lookup_age = age
            if age >= 17:
                lookup_age = 17
            elif age >= 15:
                lookup_age = 15
            
            cutoffs = CUTOFF_TIMES[event_name][gender].get(lookup_age)
        
        for swimmer in swimmers:
            if swimmer['dq_code']:
                # DQ/DNS/DNC swimmers go to separate DQ category
                classified[age]['dq'].append(swimmer)
            elif cutoffs and swimmer['time_seconds'] is not None:
                a_cutoff, b_cutoff = cutoffs
                # Compare in integer hundredths of a second to avoid IEEE-754 float drift
                # (e.g. 1:08.21 becoming 68.21000000000001 > 68.21).
                swimmer_cs = round(swimmer['time_seconds'] * 100)
                a_cs = round(a_cutoff * 100)
                b_cs = round(b_cutoff * 100)

                if swimmer_cs < a_cs:
                    classified[age]['speeding'].append(swimmer)
                elif swimmer_cs < b_cs:
                    classified[age]['a_grade'].append(swimmer)
                else:
                    classified[age]['b_grade'].append(swimmer)
            else:
                # No cutoffs defined or no valid time, put in B grade
                classified[age]['b_grade'].append(swimmer)
    
    return classified

def generate_html(event_data: Dict, classified: Dict, output_file: str):
    """Generate HTML output file"""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Swimming Results - {event_data['event_line']}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header-container {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 20px;
            flex-wrap: wrap;
            gap: 20px;
        }}
        .logo-container {{
            flex: 0 0 200px;
        }}
        .logo-container img {{
            width: 200px;
            height: 100px;
            object-fit: contain;
            display: block;
        }}
        .search-container {{
            flex: 1;
            min-width: 300px;
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        .search-box {{
            width: 100%;
            padding: 12px 20px;
            font-size: 16px;
            border: 2px solid #3498db;
            border-radius: 25px;
            outline: none;
            transition: border-color 0.3s;
            box-sizing: border-box;
        }}
        .search-box:focus {{
            border-color: #2980b9;
        }}
        .search-info {{
            margin-top: 10px;
            color: #7f8c8d;
            font-size: 14px;
            text-align: center;
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            background-color: #ecf0f1;
            padding: 10px;
            border-left: 5px solid #3498db;
        }}
        .results-container {{
            background-color: white;
            margin: 20px 0;
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th {{
            background-color: #A40000;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:hover {{
            background-color: #f8f9fa;
        }}
        .position {{
            font-weight: bold;
            color: #3498db;
        }}
        .dq {{
            color: #e74c3c;
            font-weight: bold;
        }}
        .highlight {{
            background-color: #fff59d !important;
            font-weight: bold;
            transition: background-color 0.3s;
        }}
        @media (max-width: 768px) {{
            .header-container {{
                flex-direction: column;
            }}
            .logo-container {{
                flex: 0 0 auto;
            }}
        }}
    </style>
</head>
<body>
    <div class="header-container">
        <div class="logo-container">
            <img src="https://boroughofbarnsleysc.weebly.com/uploads/1/0/7/3/107339119/published/bobsc-christmas-sprint_4.png" alt="Logo">
        </div>
        <div class="search-container">
            <input type="text" id="searchBox" class="search-box" placeholder="Search for swimmer name or club..." oninput="searchResults()">
            <div class="search-info" id="searchInfo">Type to search and highlight results</div>
        </div>
    </div>
    
    <h1>{event_data['event_line']}</h1>
"""
    
    for age in sorted(classified.keys()):
        age_data = classified[age]
        # Create age label based on the age key
        if age == 15:
            age_label = "15/16 Yrs"
        elif age == 17:
            age_label = "17 Yrs/Over"
        elif age < 15:
            age_label = f"{age} Yrs"
        else:
            age_label = f"{age} Yrs/Over"
        
        html += f'\n    <h2>{age_label} Age Group</h2>\n'
        html += '    <div class="results-container">\n'
        
        # Check if this is 9 year olds (ungraded)
        if age_data['ungraded']:
            html += '                <table>\n'
            html += '                    <tr><th>Position</th><th>Name</th><th>Club</th><th>Time</th></tr>\n'
            
            for i, swimmer in enumerate(age_data['ungraded'], 1):
                time_display = swimmer['time_str']
                
                # Add medal emoji for positions 1-6
                position_display = f'{i} &#127941;' if i <= 6 else str(i)
                
                html += f'                    <tr><td class="position">{position_display}</td><td>{swimmer["name"]}</td><td>{swimmer["club"]}</td><td>{time_display}</td></tr>\n'
            
            # Add DQ/DNS/DNC entries at the end with no position
            for swimmer in age_data['dq']:
                time_display = f'<span class="dq">{swimmer["dq_code"]}</span>'
                html += f'                    <tr><td class="position"></td><td>{swimmer["name"]}</td><td>{swimmer["club"]}</td><td>{time_display}</td></tr>\n'
            
            html += '                </table>\n'
        else:
            # Combine all swimmers into one list with position labels for graded ages
            all_swimmers = []
            
            # Add speeding tickets
            for swimmer in age_data['speeding']:
                all_swimmers.append(('S', swimmer))
            
            # Add A Grade (all of them, not just top 6)
            for i, swimmer in enumerate(age_data['a_grade'], 1):
                all_swimmers.append((f'A{i}', swimmer))
            
            # Add B Grade (all of them, not just top 6)
            for i, swimmer in enumerate(age_data['b_grade'], 1):
                all_swimmers.append((f'B{i}', swimmer))
            
            if all_swimmers:
                html += '                <table>\n'
                html += '                    <tr><th>Position</th><th>Name</th><th>Club</th><th>Time</th></tr>\n'
                
                # Generate table rows
                for position, swimmer in all_swimmers:
                    time_display = swimmer['time_str']
                    
                    # Add medal emoji for positions 1-6 only, fire emoji for S
                    if position == 'S':
                        position_display = 'S &#128293;'
                    elif position[1:].isdigit() and int(position[1:]) <= 6:
                        # A1-A6 or B1-B6 get medals
                        position_display = f'{position} &#127941;'
                    else:
                        position_display = position
                    
                    html += f'                    <tr><td class="position">{position_display}</td><td>{swimmer["name"]}</td><td>{swimmer["club"]}</td><td>{time_display}</td></tr>\n'
                
                # Add DQ/DNS/DNC entries at the end with no position
                for swimmer in age_data['dq']:
                    time_display = f'<span class="dq">{swimmer["dq_code"]}</span>'
                    html += f'                    <tr><td class="position"></td><td>{swimmer["name"]}</td><td>{swimmer["club"]}</td><td>{time_display}</td></tr>\n'
                
                html += '                </table>\n'
        
        html += '    </div>\n'
    
    html += """
    <script>
        function searchResults() {
            const searchTerm = document.getElementById('searchBox').value.trim().toLowerCase();
            const searchInfo = document.getElementById('searchInfo');
            const rows = document.querySelectorAll('.results-container table tr');
            let matchCount = 0;

            rows.forEach(row => {
                row.classList.remove('highlight');

                if (!searchTerm) {
                    return;
                }

                const cells = row.querySelectorAll('td');
                if (cells.length < 3) {
                    return;
                }

                const name = cells[1].textContent.toLowerCase();
                const club = cells[2].textContent.toLowerCase();

                if (name.includes(searchTerm) || club.includes(searchTerm)) {
                    row.classList.add('highlight');
                    matchCount++;
                }
            });

            if (!searchTerm) {
                searchInfo.textContent = 'Type to search and highlight results';
            } else if (matchCount === 0) {
                searchInfo.textContent = 'No matching results found';
            } else if (matchCount === 1) {
                searchInfo.textContent = 'Found 1 matching result';
            } else {
                searchInfo.textContent = `Found ${matchCount} matching results`;
            }
        }
    </script>
</body>
</html>"""
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)

def main():
    if len(sys.argv) < 2:
        print("Usage: python swim_results.py <input.res> [output.html]")
        print("Example: python swim_results.py CS24E209.RES results.html")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.res', '.html').replace('.RES', '.html')
    
    try:
        print(f"Processing {input_file}...")
        event_data = parse_res_file(input_file)
        print(f"Event: {event_data['event_line']}")
        
        classified = classify_swimmers(event_data)
        
        generate_html(event_data, classified, output_file)
        print(f"✓ Results written to {output_file}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()