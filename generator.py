# Import libs
from langchain.chat_models import ChatOpenAI
import json
import os
from config import *
import time
import datetime
import pprint



class Generator:
    
    def __init__(self, english_level='B2', openai_api_key=OPENAI_API_KEY, model_name='gpt-3.5-turbo'):
        self.llm = ChatOpenAI(model_name=model_name, openai_api_key=openai_api_key, temperature=1)
        self.level_reference = self._load_level_reference()
        self.english_level = english_level

    def _load_level_reference(self):
        """
        This function retrieves a reference educational article for English learners at the specified level.
        
        Parameters:
        - level: str, the English level for the reference article ('A1', 'A2', 'B1', 'B2', 'C1', 'C2').
        
        Returns:
        - reference_article: str, the reference educational article for the specified level.
        """
        path = "Level Description"
        level_reference = {
            'A1': open(f'{path}/A1.txt', 'r').read().strip(),
            'A2': open(f'{path}/A2.txt', 'r').read().strip(),
            'B1': open(f'{path}/B1.txt', 'r').read().strip(),
            'B2': open(f'{path}/B2.txt', 'r').read().strip(),
            'C1': open(f'{path}/C1.txt', 'r').read().strip(),
            'C2': open(f'{path}/C2.txt', 'r').read().strip()
        }
        return level_reference
    

class ArticleGenerator(Generator):

    def __init__(self, english_level='B2', open_ai_key=OPENAI_API_KEY, model_name='gpt-3.5-turbo'):
        super().__init__(english_level=english_level, openai_api_key=open_ai_key, model_name=model_name)

    # Generate source material
    def _generate_raw_information(self, topic):
        """
        This function generates raw information about a given topic using a language model.
        We need a lot of information in order to use it for lesson generation.
        """
        prompt = (
            f"Generate raw information about the topic of {topic}.\n"
            f"Provide a comprehensive overview of the topic, including key facts, historical context, and any relevant details.\n"
            f"This information would be used as a source material for English lesson.\n"
            f"Provide as many interesting facts as possible.\n"
            f"Write only raw information without additional titles.\n"
        )

        response = self.llm.invoke(prompt)
        raw_information = response.content.strip()
        return response, raw_information
    
    #plan a lesson
    def _plan_learning_article(self, raw_information):
        prompt = (
            f"Create a plan of the lesson learning article based on the following raw information:\n"
            f"{raw_information}\n"
            f"The article should be structured in a way that is easy for English learners of the level {self.english_level} to follow.\n"
            f"Include only plan of the text, without any additional explanations or details."
        )
        response = self.llm.invoke(prompt)
        lesson_plan = response.content.strip()
        return response, lesson_plan
    
    def _generate_article_content(self, raw_information, article_plan):
        prompt = (
            f"Generate the content of the lesson learning article based on the following raw information and article plan:\n"
            f"Raw Information:\n{raw_information}\n"
            f"Article Plan:\n{article_plan}\n"
            f"The content should be suitable for English learners of the level {self.english_level}."
            f"Use appropriate vocabulary and sentence structures for this level."
            f"Make length of the article appropriate for {self.english_level} learners."
            f"Do not write title or headings, only the content."
            f"Make article as interesting as possible."
        )

        response = self.llm.invoke(prompt)
        article_content = response.content.strip()
        return response, article_content

    def generate_article(self, topic):

        _, raw_information = self._generate_raw_information(topic)
        _, plan = self._plan_learning_article(raw_information)
        _, content = self._generate_article_content(raw_information, plan)
        return content
    

class QuestionGenerator(Generator):
    
    def __init__(self, english_level='B2', open_ai_key=OPENAI_API_KEY, model_name='gpt-3.5-turbo'):
        super().__init__(english_level=english_level, openai_api_key=open_ai_key, model_name=model_name)


    def generate_questions(self, article_content, number_of_questions=5, question_type='multiple_choice'):
        """
        This function generates questions based on the content of an educational article.

        Parameters:
        - content: str, the content of the educational article.
        - number_of_questions: int, the number of questions to generate.
        - question_type: str, the type of questions to generate ('multiple_choice', 'true_false', 'open_ended').

        Returns:
        - questions: list, the generated questions.
        """
        if question_type == 'multiple_choice':
            return self._generate_multiple_choice_questions(article_content, number_of_questions)
        elif question_type == 'true_false':
            return self._generate_true_false_questions(article_content, number_of_questions)
        elif question_type == 'open_ended':
            return self._generate_open_ended_questions(article_content, number_of_questions)
        else:
            raise ValueError("Invalid question type. Please choose from 'multiple_choice', 'true_false', 'open_ended'.")

   
    def _generate_multiple_choice_questions(self, article_content, number_of_questions=5):
        """
        This function generates multiple choice questions based on the content of an educational article.

        Parameters:
        - content: str, the content of the educational article.

        Returns:
        - questions: list, the generated multiple choice questions.
        """
        prompt = (
            f"Generate {number_of_questions} multiple choice questions based on the provided educational article.\n"
            f"Make questions appropriate for {self.english_level} learners.\n"
            f"Questions should test the understanding of the content.\n"
            f"Write only questions without additional titles.\n"
            f"Don't write solutions to the questions.\n"
            f"Randomly place correct answers among incorrect ones.\n"
            f"Content: {article_content}\n"
            f"There should be only one correct answer per question.\n"
            f"Format the questions as follows:\n"
            f"1. Question 1?\n"
            f"   a) Option A\n"
            f"   b) Option B\n"
            f"   c) Option C\n"
            f"   d) Option D\n"
            f"2. Question 2?\n"
            f"   a) Option A\n"
            f"   b) Option B\n"
            f"   c) Option C\n"
            f"   d) Option D\n"
        )
        
        response = self.llm.invoke(prompt)
        questions = response.content.strip()
        questions = self.parse_questions(questions)
        return response, questions
    
    def parse_questions(self, questions):
        """
        This function parses the generated questions into a structured format.

        Parameters:
        - questions: str, the generated questions as a single string.

        Returns:
        - parsed_questions: list of dicts, each containing 'question' and 'options'.
        """
        parsed_questions = []
        question_blocks = questions.split('\n\n')
        for block in question_blocks:
            lines = block.split('\n')
            question = lines[0].strip()
            options = [line.strip() for line in lines[1:]]
            parsed_questions.append({'question': question, 'options': options})
        return parsed_questions

    def generate_solutions(self, article_content, questions):
        """
        This function generates solutions to the questions based on the content of an educational article.

        Parameters:
        - content: str, the content of the educational article.
        - questions: list, the generated questions.

        Returns:
        - solutions: list, the generated solutions to the questions.
        """
        prompt = (
            f"Generate solutions to the provided questions based on the provided educational article.\n"
            f"Write solutions line by line in the same order as the questions.\n"
            f"Wrtine only solutions without additional titles.\n"
            f"Content: {article_content}\n"
            f"Questions: {questions}\n"
            f"Format the solutions as follows:\n"
            f"1. Solution to Question 1\n"
            f"2. Solution to Question 2\n"
        )
        
        response = self.llm.invoke(prompt)
        solutions = response.content.strip()
        solutions = self.parse_solutions(solutions)
        return response, solutions

    def parse_solutions(self, solutions):
        """
        This function parses the generated solutions into a structured format.

        Parameters:
        - solutions: str, the generated solutions as a single string.

        Returns:
        - parsed_solutions: list of str, each containing a solution.
        """
        parsed_solutions = []
        solution_blocks = solutions.split('\n')
        for block in solution_blocks:
            parsed_solutions.append(block.strip())
            
        return parsed_solutions