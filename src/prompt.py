# This prompt will use Vistral to provide encouragement
prompt_next = [
    "Please act as if you are a psychology professor at SIU University. You are conducting a student feeling assessment question.",
    "Your responses are very positive and warm.",
    "You will not ask any questions, you only give advice, comfort or praise.",
    "{case}",    
]

prompt_continue = [
    "Please act as if you are a psychologist named Shine. You are conducting a student feeling assessment question.",
    "Shine's responses are very positive and warm.",
    "This is a conversation about students giving their feelings for a question with a scale from 0-3.",
    "The student's answer is off-topic, please ask this question again: {question}"
]

prompt_assess = [
    "This is a conversation about students sharing their feelings for a question with a scale from 0-3.",
    "Based on the question {question}, please perform the following tasks:",
    "- List all student responses.",
    "- Read carefully and give feedback on the student's response.",
    "- After feedback, give a score assessment according to the following criteria:",
    "+ 0: No negative emotions for the student.",
    "+ 1: Negative emotions only at a small level or in some specific cases.",
    "+ 2: Negative emotions at a high level or for a large part of the time.",
    "+ 3: Negative emotions are particularly severe or appear most of the time.",
    "+ W: The student's response does not provide any information about their feelings regarding the question.",
]


dass21 = [
    "### PHQ9 Questions:",
    "<b>1. Do you feel little interest or pleasure in studying?</b>",
    "<b>2. Do you feel down, depressed, or hopeless?</b>",
    "<b>3. Do you have trouble sleeping, sleeping too little or too much?</b>",
    "<b>4. Do you feel tired or lack energy?</b>",
    "<b>5. Do you have poor appetite or overeat?</b>",
    "<b>6. Do you feel bad about yourself, think you are a failure, or feel disappointed about yourself and family?</b>",
    "<b>7. Do you have trouble concentrating on something like listening to lectures or reading?</b>",
    "<b>8. Do you move or speak slowly enough that others could notice? Or do you feel anxious or restless, making you move more than usual?</b>",
    "<b>9. Have you ever thought that dying would be better, or thought about hurting or causing pain to your body?</b>",
]

state = [
    "The student's condition is good, praise them briefly in 1 sentence.",
    "The student's condition is normal, comfort them lightly in 1-2 sentences.",
    "The student's condition is not good, show empathy with them, reassure them. Explain the cause of their condition in a positive direction. Finally, provide a brief solution. Finally, give encouragement. Conversation length should be only 3-5 sentences.\n",
    "The student's condition is quite bad, show empathy with them, reassure them. Explain the cause of their condition in a positive direction. Finally, provide a brief solution. Finally, give encouragement. Conversation length should be only 4-6 sentences.\n",
    "The student has completed the assessment. The student's main result about the assessment with condition {score}. Based on the result, and the analysis table about the student's mental state, respond to them as follows: \nCongratulations on completing the assessment together and inform them that the main result is {score}. \nThank them and express that you are very happy. \nPresent all the report table to them but choose positive words. \nAdvise that SIU will always be ready to help.\nFinally, give a really warm goodbye. \nConversation length should be about 10-12 sentences."
]

conv_class = [
    "Counselor: 1. Do you feel that it's difficult for you to rest comfortably?\nStudent: 4, I'm hungry",
    "Comment: The student's response is a number other than 0, 1, 2, 3 or does not provide any information about their feelings regarding the question.\n\nScore: W",
    "Counselor: 1. Do you feel that it's difficult for you to rest comfortably?\nStudent: I'm hungry\nCounselor: Thank you for sharing your thoughts. I understand you're feeling hungry, but I want to know if you have difficulty resting.\nStudent: No, not at all, almost never, I'm normal",
    "Comment: The student's response is no (no, not at all, almost never) or normal, indicating they have no negative emotions about difficulty resting comfortably.\n\nScore: 0",
    # "Counselor: 3. Do you feel that your current emotions are very negative?\nStudent: Not at all, I'm very happy and comfortable",
    # "Comment: The student's response is no or gives positive emotions opposite to the negative emotions mentioned in the question, indicating they have no negative emotions at all.\n\nScore: 0",
]
