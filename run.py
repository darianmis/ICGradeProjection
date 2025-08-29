# Import required libraries
import re
import pandas as pd
import os
import PyPDF2

# Function to read text from PDF
def read_pdf(file_path):
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text

# Main execution starts here
if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(base_dir, "report.pdf")
    pdf_text = read_pdf(pdf_path)

    lines = pdf_text.split("\n")

    # Extract student first name
    student_first_name = "Student"
    if lines[3]:
        student_first_name = lines[3].split(", ")[-1].split(" ")[0].strip()

    # Initialize GPA and percentile variables
    weighted_gpa = None
    unweighted_gpa = None
    percentile = None

    # Extract GPAs and percentile from PDF text
    for line in lines:
        if "Cumulative GPA" in line and "(Weighted)" in line:
            weighted_gpa = float(line.split()[-1])
        elif "Cumulative GPA" in line and "(Unweighted)" in line:
            unweighted_gpa = float(line.split()[-1])
        elif "Percentile" in line:
            try:
                percentile = float(line.split()[-1].replace('%',''))
            except:
                pass

    # Print summary statistics
    print("Weighted GPA:", weighted_gpa)
    print("Unweighted GPA:", unweighted_gpa)
    print("Percentile:", percentile)

    # Extract semester GPAs
    semester_gpas = []

    for i, line in enumerate(lines):
        if line.startswith("Credit:") and "GPA:" in line and "U/W GPA:" in line:
            term_gpa_match = re.search(r'GPA:\s*([\d.]+)', line)
            uw_gpa_match = re.search(r'U/W GPA:\s*([\d.]+)', line)
            if term_gpa_match and uw_gpa_match:
                for j in range(i - 1, -1, -1):
                    if "Term" in lines[j] and "Grade" in lines[j]:
                        term_name = lines[j].strip()
                        break
                semester_gpas.append({
                    'term': term_name,
                    'gpa': float(term_gpa_match.group(1)),
                    'uw_gpa': float(uw_gpa_match.group(1))
                })

    # Create DataFrame for GPAs
    gpa_df = pd.DataFrame(semester_gpas)
    print("\nGPA by Semester:")
    print(gpa_df)

    # Import plotting libraries
    import numpy as np
    import matplotlib.pyplot as plt

    # Prepare data for plotting and projection
    x = np.arange(len(gpa_df))  # Use index as time step
    y_weighted = gpa_df['gpa'].values
    y_unweighted = gpa_df['uw_gpa'].values

    poly_weighted = np.poly1d(np.polyfit(x, y_weighted, 2))
    poly_unweighted = np.poly1d(np.polyfit(x, y_unweighted, 2))

    future_x = np.arange(8)
    predicted_weighted = poly_weighted(future_x)
    predicted_unweighted = poly_unweighted(future_x)

    # Plot GPA projections
    plt.figure(figsize=(8, 5))
    plt.plot(future_x, predicted_unweighted, 'bo-', label="Unweighted GPA (blue)")
    plt.plot(future_x, predicted_weighted, 'ro-', label="Weighted GPA (red)")
    plt.xticks(future_x, [str(i) for i in range(1, 9)])
    plt.yticks(np.arange(0.0, 5.1, 0.5))
    plt.xlabel("Semester Index")
    plt.ylabel("GPA")
    plt.title(f"{student_first_name}'s GPA Projection")
    plt.ylim(0.0, 5.0)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()