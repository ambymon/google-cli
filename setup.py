from setuptools import setup, find_packages

setup(
    name="gcli",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "google-api-python-client>=2.100.0",
        "google-auth-oauthlib>=1.0.0",
        "google-auth-httplib2>=0.2.0",
        "click>=8.0.0",
    ],
    entry_points={
        "console_scripts": [
            "gcli=gcli.main:cli",
        ],
    },
)
