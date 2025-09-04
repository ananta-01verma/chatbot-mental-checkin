from .prompt import prompt_next, prompt_continue, prompt_assess, dass21, state, conv_class
from .utils import VistralChatbot, PhoGPTChatbot
import re
import json
from datetime import datetime
from pathlib import Path
import csv
from .end import Bye

RESULT_PATH = Path(__file__).resolve().parents[1] / "result" / "run"
# question = dass21[1] + "\nAssessment on a scale from 0 to 3, where 0 is \"not at all\" and 3 is \"very much.\""
# question = dass21[1] + "\n\nYou can share your feelings about this question?\n\n"
question = dass21[1] + "\n\nYou can share your feelings about this question?"

class Execcute:
    def __init__(
        self, 
        model,
        conv = [{"role": "SIU Professor", "content": question}],
        start = 0,
        score = [],
        state = True,
        check_info = False,
        student_id = "",
        full_name = "",
        birth_year = "", 
        class_name = "",
        ):
        """This function is to run the chatbot
        """
        
        self.vistral = model
        self.conv = conv
        self.start = start
        self.score = score
        self.state = state
        self.check_info = check_info
        self.student_id = student_id
        self.full_name = full_name
        self.birth_year = birth_year
        self.class_name = class_name
        # print("check", self.conv)
        
    def get_info(self, student_id, full_name, birth_year, class_name):
        self.student_id = student_id
        self.full_name = full_name
        self.birth_year = birth_year
        self.class_name = class_name
        self.check_info = True
    
    def get_session(self):
        # print("check1", self.conv)
        return self.conv, {
            "start" : self.start,
            "score" : self.score,
            "state" : self.state,
            "check_info" : self.check_info,
            "student_id" : self.student_id,
            "full_name" : self.full_name,
            "birth_year" : self.birth_year, 
            "class_name" : self.class_name,
        }
        
        
    def _add(self, conv: list):
        """This function creates conversation templates when passing a list

        Args:
            conv (list): first element is user, second is assistant, and so on
        >>> _add([
            "Hello, I'm a student",
            "Hello, I'm a chatbot"
        ])
        [{
            "role": "user", 
            "content": "Hello, I'm a student"
        },
        {
            "role": "assistant", 
            "content": "Hello, I'm a chatbot"
        }
        ]
        """
        temp = [] # Save conversation
        # Use loop to create template
        for paragraph in range(0, len(conv), 2):
            user = {
                "role": "user", 
                "content": conv[paragraph]
            }
            assistant = {
                "role": "assistant", 
                "content": conv[paragraph+1]
            }
            temp.append(user)
            temp.append(assistant)
        return temp
    
    def __seeTerminal(self, name: str, value):
        # Observe chatbot running
        print(f"------------------{name}-----------------------------")
        print(value)
        print(f"------------------{name}-----------------------------\n")

    def _get_ques(self):
        if len(self.score) >= 9:
            return "Thank you for going through this pleasant process with me. Before ending our conversation, please fill in your information and press confirm. When you're done confirming, please message me back. Thank you for spending time with me."
        # Save the last position when getting a new question
        self.start = len(self.conv)
        # Get the question
        question = dass21[len(self.score)+1] + "\n\nYou can share your feelings about this question?"
        return question
        
    def _assess(self, conv: str, add = False):
        # Function to assess conversation quality
        question = dass21[len(self.score)]
        prompt = "\n".join(prompt_assess).format(question = question)
        ans = self.vistral.call(conv, prompt, specific = True, add = add)
        
        return ans
    
    def _next(self, conv, types):

        case = state[types]
        question = dass21[len(self.score)]
        if types==4:
            case = case.format(score = self._classify_level(sum(self.score)))
        prompt = "\n".join(prompt_next).format(question = question, case = case)

        ans = self.vistral.call(conv, prompt)
        if types!=4:
            self.score.append(int(types))
            
        return ans
    
    # def _continue(self, conv):

    #     question = dass21[len(self.score)]
    #     prompt = "\n".join(prompt_continue).format(question = question)
    #     add =  f"This is a new student conversation, the student's response is not enough to assess, please ask this question again {question}\n"
    #     ans = self.vistral.call(add + conv + "\nSIU Professor: ", prompt)
    #     return ans
    
    def _continue(self, conv):

        ans = "I'm sorry, I don't have enough ability to assess your score, can you write it again?"
        question = dass21[len(self.score)+1]
        return ans + "\n" + question + "\n\n Suggestion: you can write the number representing the score for the question above: \n0. Not at all\n1. Several days\n2. More than half the time\n3. Nearly every day"

    
    def _transform(self, all = False):
        # Transform conversation to pass to chatbot
        reconv = ""
        start = self.start if not all else 0
        for paragraph in self.conv[start:]: 
            reconv += paragraph["role"] + ": " + paragraph["content"] + "\n"
        return str(reconv)
    
    def _getNumber(self, sentence):
        # Find and get all numbers in the text
        numbers = re.findall(r'\d+', sentence)
        # Get the last number in the list
        last_number = int(numbers[-1])
        return last_number
    
    def _save(self):
        current_datetime = datetime.now()
        # Data you want to save
        state = self._classify_level(sum(self.score))
        data = [
            self.student_id,
            self.full_name,
            self.birth_year,
            self.class_name,
            self.score,
            state,
            self.conv,
            current_datetime.strftime('%Y-%m-%d_%H-%M-%S')
        ]

        # File path to save
        file_path = RESULT_PATH / "data.csv"
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Check if file exists
        file_exists = file_path.exists()

        # Save data to CSV file
        with open(file_path, 'a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:  # Write header if file doesn't exist
                writer.writerow(['student_id', 'full_name', 'birth_year', 'class_name', 'score', 'state', 'conv', 'timestamp'])
            writer.writerow(data)

        print("CSV file saved successfully")

    def _classify_level(self, x):
        # PHQ-9 severity thresholds
        if x <= 4: return "Minimal depression"
        elif 5 <= x <= 9: return "Mild depression"
        elif 10 <= x <= 14: return "Moderate depression"
        elif 15 <= x <= 19: return "Moderately severe depression"
        else: return "Severe depression"
            
    def _end(self):
        if self.state:
            if self.check_info:
                # Transform to pass to chatbot
                conv = Bye(self.score)
                conversation = conv.dontknow(); self.__seeTerminal("conversation", conversation) 
                ans = self._next("---\n" + conversation + "\n---\nPlease repeat the above notification to the student. Don't analyze too long.", 4) # Initial response
                # print(ans)
                self.conv.append({"role": "SIU Professor", "content": ans}) # Add conversation
                self._save()
                self.conv = "End"
                self.state = False
                return ans
            else:
                return "Thank you for going through this pleasant process with me. Before ending our conversation, please fill in your information and press confirm. When you're done confirming, please message me back. Thank you for spending time with me."
        else:
            end1 = "The conversation has ended. Thank you for being patient with me until the final question. Here are your results: \n"
            total_score = sum(self.score)
            percent = round((total_score / 27) * 100)
            category = self._classify_level(total_score)
            per_question = ", ".join(str(s) for s in self.score)
            # Simple recommendation based on PHQ-9 category
            if total_score <= 4:
                rec = "Recommendation: Maintain healthy routines (sleep, activity, social time)."
            elif total_score <= 9:
                rec = "Recommendation: Try self-care strategies (journaling, mindfulness, exercise); monitor mood."
            elif total_score <= 14:
                rec = "Recommendation: Consider talking with a counselor; increase supportive activities."
            elif total_score <= 19:
                rec = "Recommendation: Professional support recommended; speak with a mental health professional."
            else:
                rec = "Recommendation: Please seek professional help promptly; if in crisis, contact emergency services."

            end2 = (
                f"Score: {total_score}/27 ({percent}%)\n"
                f"Severity: {category}\n"
                f"Per-question scores: [{per_question}]\n"
                f"{rec}"
            )
            self.state = False

        return end1 + end2

    def execcute(self, ans):
        # print("check2", self.conv)
        """Execute chatbot

        Args:
            ans (string): Pass user response
        """
        self.ans = ans
        # Response when conversation ends
        if not self.state or len(self.score) >= 9 or self.ans == "end":
            ans = self._end()
            # print("Here: ", ans)
            return ans
              
        # Quick response when only sending number
        if len(self.ans)==1 and self.ans in "0123":
            self.score.append(int(self.ans))
            self.conv.append({"role": "Student", "content": self.ans})
            question = self._get_ques()
            
            if len(self.score) < 9:
                self.conv.append({"role": "SIU Professor", "content": question})
            # print("question:", question)
            return question
        
        # Save conversation
        self.conv.append({"role": "Student", "content": self.ans})
        # Transform to pass to chatbot
        conversation = self._transform(); self.__seeTerminal("conversation", conversation) 
        # Pass it in
        cls = self._assess(conversation, self._add(conv_class)); self.__seeTerminal("classification", cls)
        
        if "w" in cls.lower(): # If not yet assessed
            ans = self._continue(conversation); self.__seeTerminal("Respond", ans)
            self.conv.append({"role": "SIU Professor", "content": ans}) # Add response

        else:
            types = self._getNumber(cls); self.__seeTerminal("Score", types) # This is the score
            
            ans_initial = self._next(conversation + "\nSIU Professor: ", types) # Initial response
            self.conv.append({"role": "SIU Professor", "content": ans_initial}) # Add conversation

            question = self._get_ques() # Question            
            ans = ans_initial + "\n\n" + question
            self.__seeTerminal("Respond", ans)
            self.conv.append({"role": "SIU Professor", "content": question}) # Add conversation

        return ans