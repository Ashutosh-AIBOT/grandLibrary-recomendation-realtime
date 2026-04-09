from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

## edit below variables as per your requirements -
REPO_NAME = "GrandLibrary-AI"
AUTHOR_USER_NAME = "Ashutosh"
SRC_REPO = "books_recommender"
LIST_OF_REQUIREMENTS = []


setup(
    name=SRC_REPO,
    version="1.0.0",
    author="Ashutosh",
    description="Grand Library AI — Premium ML-based Discovery Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Ashutosh/GrandLibrary-AI",
    author_email="ashutosh@example.com",
    packages=find_packages(),
    license="MIT",
    python_requires=">=3.8",
    install_requires=LIST_OF_REQUIREMENTS
)
