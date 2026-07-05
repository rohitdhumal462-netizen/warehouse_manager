class Experience:
    """
    Experience Data Model Definition
    
    Firestore Collection: 'portfolios/{userId}/experiences'
    Document ID: Firestore auto-generated
    
    Fields:
        role (str): Job role or position title.
        company (str): Company or organization name.
        startDate (str): Position start date (e.g. 'YYYY-MM-DD').
        endDate (str): Optional position end date (or 'Present').
        description (str): Experience description/bullet points.
        order (int): Display sorting order.
    """
    def __init__(self, role, company, start_date, end_date=None, description="", order=0):
        self.role = role
        self.company = company
        self.start_date = start_date
        self.end_date = end_date
        self.description = description
        self.order = order

    def to_dict(self):
        return {
            "role": self.role,
            "company": self.company,
            "startDate": self.start_date,
            "endDate": self.end_date,
            "description": self.description,
            "order": self.order
        }
