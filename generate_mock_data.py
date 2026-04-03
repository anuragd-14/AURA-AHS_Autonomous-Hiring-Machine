import pandas as pd
import random
import os

def generate_data(num_records=1000, batch_index=1):
    os.makedirs("data", exist_ok=True)
    
    first_names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace", "Liam", "Olivia", "Noah", "Emma", "Oliver", "Charlotte"]
    last_names = ["Smith", "Jones", "Williams", "Brown", "Taylor", "Miller", "Wilson", "Moore", "Anderson", "Thomas", "Jackson", "White"]
    
    good_tech_answers = [
        "We can use Next.js for SSR, ensuring strong SEO. I also implemented a caching layer with Redis to lower latency.",
        "I built a microservices architecture using FastAPI and Kafka. It scales effortlessly and allows for independent deployment.",
        "My primary strength is Linux kernel development. I maintain distributed codebases.",
        "I have experience with React and Node.js. I built a REST API that served over 10k requests per minute.",
        "For the database, PostgreSQL handles relational data well, and I used Elasticsearch for the search feature.",
        "I optimized our Docker builds using multi-stage builds, reducing image size by 70%.",
        "Used Python, pandas, and scikit-learn to build a predictive model deployed via a Flask API."
    ]
    
    ai_slop_answers = [
        "In today's rapidly evolving technological landscape, it is a testament to the crucial role of AI. I will delve into the integration.",
        "To achieve a comprehensive overview, we must ensure seamless integration. I'd be happy to help delve into the solutions.",
        "As an AI, I believe a testament to good design is seamless architecture.",
        "It plays a crucial role in today's rapidly evolving market. Delve deeper into the robust architecture."
    ]
    
    copied_answer = "This is a highly specific string representing a WhatsApp copy ring. We all pasted this exact text!"
    
    data = []
    
    for i in range(num_records):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"{name.lower().replace(' ', '.')}@example.com"
        
        if random.random() < 0.10: github = None
        else: github = f"https://github.com/{name.lower().replace(' ', '')}{random.randint(1, 999)}"
        
        rand_val = random.random()
        if rand_val < 0.05: answer = copied_answer
        elif rand_val < 0.25: answer = random.choice(ai_slop_answers)
        elif rand_val < 0.40: answer = "yes"
        else: answer = random.choice(good_tech_answers)
            
        data.append([name, email, github, answer])
        
    df = pd.DataFrame(data, columns=["Name", "Email", "GitHub_Link", "Technical_Answer"])
    file_path = f"data/mock_applicants_batch_{batch_index}.csv"
    df.to_csv(file_path, index=False)
    print(f"✅ Generated {num_records} applicants to {file_path}!")

if __name__ == "__main__":
    for batch in range(1, 6):
        generate_data(num_records=1100, batch_index=batch)
