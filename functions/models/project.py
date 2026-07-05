class Project:
    """
    Project Data Model Definition
    
    Firestore Collection: 'portfolios/{userId}/projects'
    Document ID: Firestore auto-generated
    
    Fields:
        title (str): Title of the software project card.
        description (str): Elaborated description of the project.
        link (str): Optional external URL to project live demo/code repo.
        imageURL (str): Optional preview image url.
        order (int): Display sorting order.
    """
    def __init__(self, title, description="", link=None, image_url=None, order=0):
        self.title = title
        self.description = description
        self.link = link
        self.image_url = image_url
        self.order = order

    def to_dict(self):
        return {
            "title": self.title,
            "description": self.description,
            "link": self.link,
            "imageURL": self.image_url,
            "order": self.order
        }
