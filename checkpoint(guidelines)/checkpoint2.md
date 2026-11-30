# Parts 2-5
=================================================================================================
## 2. Relational Schema
Translate your ER diagram into a relational schema. For each table, list:

Table name.
Attributes.
Primary key.
Candidate keys, if any.
Foreign keys, if any.
Referenced table for each foreign key.
Example format:

Persons(ssn, name, address, phone)

Primary key: ssn
Candidate key: (name, address)
Foreign keys: none
Your schema should include at least 8 tables and should show how your many-to-many relationship is implemented using a bridge table.

=================================================================================================
## 3. Functional Dependencies
List the non-trivial functional dependencies that apply to your tables.

You do not need to list trivial functional dependencies.

Example:

For the table:

Students(student_id, email, student_name, major)

Possible functional dependencies:

student_id → email, student_name, major
email → student_id, student_name, major
Your functional dependencies should support your discussion of normalization.

=================================================================================================
## 4. Normalization Analysis
Discuss whether your tables are in 3NF. For each major table, briefly explain whether it satisfies 1NF, 2NF, and 3NF. If a table is not in 3NF, explain:

•    Which dependency causes the issue.
•    Why your team decided to keep the design.
•    What tradeoff is involved.

 The goal is not only to claim that the schema is normalized, but to show that your team understands the design choices.

=================================================================================================
## 5. Initial Data Dictionary
For each table and attribute, please include:

Table name.
Attribute name.
Data type.
Meaning of the attribute.
Primary key or foreign key status, if applicable.
Data source.
Notes about cleaning, transformation, or assumptions.
Also identify the role of each table, such as:  Core entity table or Bridge table.

=================================================================================================