# ISM 2411 capstone-capstone_finance.csv analysis
# Author: [Jovahn Nickerson]
# Date: [12/6/2026]
# AI disclosure: I only used AI to help with certain syntaxs with the graphs like the scatter plot and the abr and how to put my file into a png.
# Business question 1- Which industry has the lowest average credit score, and what does it suggest about the potential lending risk for the bank I'm working for?
# Business question 2- Which region generates the highest total profit for my bank which could make us focus on those specific regions to increase lending operations.
# Business question 3- What industries borrow the most money from my bank, and do they give us the most profit?
#1 Load 

import pandas as pd

df = pd.read_csv("data/capstone_finance.csv")   #    your dataset's file name
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# application date has 30 lines that are missing.
# 128 region region values are missing.
# 91 credit score values are missing. 
# values in the columns are Loan ID, Application date, Industry, Region, Loan amount, interest rate, Term months, Credit score, employees, loan status, and profit.
# Shape of the dataset is (5000,11) 5000 rows and 11 columns.


#2 Clean

df.columns = df.columns.str.lower().str.replace(" ", "_")# This makes the column names easier to read and reference for analysis. 

# df = df.dropna(subset=["application_date"]) df.dropna(subset=["application_date"]) Commeneted this out and kept the application dates that are missing because we can still analyze profit via region and industry without them and that can still end up with quality business decisions. 

df["application_date"] = pd.to_datetime(df["application_date"], errors="coerce")# This has the python read application dates as actual dates and not as a string which allows for easier analysis because the dates are in order. If theres a missing date it wont have an error. 
# Leave missing dates as NAT so we cant affect the accuracy of the profit analysis over time.

df["loan_amount"] = df["loan_amount"].str.replace("$", "", regex=False)
df["loan_amount"] = df["loan_amount"].str.replace(",", "", regex=False).astype(float) # this gets rid of the dollar signs and commas in the column for loan amount so python doesnt read it as a string and reads it as a value which will allow a bank to make analysis easier and more accurately.

df["profit"] = df["profit"].str.replace("$", "", regex=False)
df["profit"] = df["profit"].str.replace(",", "", regex=False).astype(float) # this gets rid of the dollar signs and commas in the column for profit so python doesnt read it as a string and reads it as a value.  


positive_profit = df[df["profit"] > 0]# separates positive profit values from negative profit values so we can analyze it easier and get a more accurate representation upon which regions, industries end up giving us the most financial loss. 
negative_profit = df[df["profit"] < 0]

#df = df[df["employees"] != 9999] While the 3 entries that have 9999 employees are outliers, it is still rational to keep them in because it doesnt impact profit analysis from the loan given.  


# reviewing the csv there are not any that i see that are values of outliers from loan amount and/or profit. 

df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())# This gives a numerical value for all credit scores that are missing and credit score is the only missing value I can use because it would be illogical to use region and application date as the median.
df["region"] = df["region"].fillna("Unknown") # This gives us an easier way to interpret the region and make it clear it is unknown instead of trying to figure out how to put a label on it. 
 # fix inconsistent input entries with the application dates.
df["application_date"] = pd.to_datetime(
    df["application_date"], format="mixed", errors="coerce"
)# This fixes the inconsistent application dates entry so they'll all be month-date-year and not / or the whole month. This will make it easier to see what time people are borrowing the most.
# Fix the capitalization on the input for which industry is receiving the loan



df["industry"] = df["industry"].str.strip().str.title()
df["industry"] = df["industry"].replace(
 {"Resturants": "Restaurants", "constrction": "Construction"} # replaces the typos between those two words for those two occupations in the industry column. Doesnt start confusion and makes analysis more efficient.
 )
# Run the terminal to see what has been cleaned up. 
print(df.isnull().sum())
print(df.duplicated().sum())
print(df.shape) 

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape) # shows me what rows have been removed and my clean shape. 

#3 Derived columns

df["profit_margins"] = df["profit"] / df["loan_amount"] * 100 # identifying profit margins allow us to see where mooney that is being lended is used more effciently so for future decisions we can make better ones to increase our profit.
df["month"] = df["application_date"].dt.month # This shows monthly borrowing that the bank can track.
df["quarter"] = df["application_date"].dt.quarter # Calculates quarterly borrowing the bank can track.
print(df.head())

#4 descriptive summary
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nprofit by industry:")
print(df.groupby("industry")["profit"].sum().sort_values(ascending=False))
# This allows us to see which industry gives us the most profit and which one has us losing the most money and focus more of our attention on the industries that gain us the most profit like health care. 

#5 Business question 1

#  Which industry has the lowest average credit score, and what does it suggest about the potential lending risk for the bank I'm working for?

# calculating the average credit score
avg_credit_score = df.groupby("industry")["credit_score"].mean().sort_values() # This allows me to see whos credit scores mean is the highest which is important in analyzing my question.
print(avg_credit_score)

industry_analysis = df.groupby("industry").agg(
    {"credit_score": "mean", "profit": "sum"}
)
print(industry_analysis)# This shows credit score side by side with profit from each industry to see if credit score indicates a huge lending risk with an industry.

import matplotlib.pyplot as plt # This starts my scatter plot. 


plt.scatter(industry_analysis["credit_score"], #This allows me to make a scatteer plot for credit score and profit. 
            industry_analysis["profit"]) 


for industry in industry_analysis.index:
    plt.annotate(industry,
                 (industry_analysis.loc[industry, "credit_score"], #This signifies one of my variables.
                  industry_analysis.loc[industry, "profit"]))# This is another variable

plt.xlabel("Average Credit Score") #My X axis is average credit score
plt.ylabel("Total Profit ($)") #Y axis is total profit.
plt.title("Credit Score vs. Profit by Industry") #Title of the graph
plt.tight_layout()
plt.savefig("charts/credit_score_analysis.png", dpi=300, bbox_inches="tight")
plt.show() # prints my scatter plot.

# The scatter plot shows that while there is some evidence of a coorelation related to credit score and profit such as technology and professional services having between 689 and 690 credit score and the profit was $1391059.53 for health care and $1709291.29 for professional services , it is not 100% conclusive that just because the credit score isnt in the upper quartiles means there is a lack of profit, however, there is a bigger risk with certain industries that have lower credit scores because like health care, agriculture has a 690 average credit score but $-262955.57 profit.  

# Question 2

#Which region generates the highest total profit for my bank which could make us focus on those specific regions to increase lending operations?

profit_by_region = df.groupby("region")["profit"].sum() # This gives me each regions profit.
print(profit_by_region)

profit_by_region.sort_values(ascending=False).plot(kind="barh") # making my bar chart horizontal because when it was vertical it was harder to interpret.

plt.ylabel("Region") # Puts region as my y axis
plt.xlabel("Total Profit ($)")# puts region as my x
plt.title("Total Profit by Region")# Titles my graph
plt.tight_layout()
plt.savefig("charts/graph2.png", dpi=300, bbox_inches="tight")
plt.show()
# What ended up being the most profitable reason based on the graph was Tampa bay with $322082.05. Therefore we should target most lending operations to Tampa Bay. 

# Question 3 
#What industries borrow the most money from my bank, and do they give us the most profit?
loan_analysis = df.groupby("industry").agg(
    {"loan_amount": "sum", "profit": "sum"}
)
# This allows me to see which industries have the highest loan amount with the profit numbers right beside it. 

print(loan_analysis)

plt.figure()

plt.scatter(loan_analysis["loan_amount"], # using a scatter plot because its easiest to identify between loan amount and profit amount for each industry. 
            loan_analysis["profit"])

# Label each point with its industry name
for industry in loan_analysis.index:
    plt.annotate(industry,
                 (loan_analysis.loc[industry, "loan_amount"], # Looping through each industry to identify the loan amount and profit so we can analyze if borrowing large sums of money leads to gains. 
                  loan_analysis.loc[industry, "profit"]))

plt.xlabel("Total Loan Amount ($)") # x axis loan amount
plt.ylabel("Total Profit ($)") # Y axis total profit.
plt.title("Loan Amount vs. Profit by Industry")
plt.ticklabel_format(style="plain")
plt.xticks(fontsize=6)
plt.tight_layout()
plt.savefig("charts/industry_loan_amount.png", dpi=300, bbox_inches="tight")
plt.show()
# The conclusion I found is that there isn't necessarily a coorelation between the money that we lend to certain industries in terms of volume and then returned profit such as restaurants high loan amount but negative profit, however, we do get the most profit with health care and professional services when it comes to lending so if we were to lend money to a certain industry I would recommend putting forth a lot of attention to either professional services or health care in order to maximize our profit returns. 

#8 save clean data
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")








