-- Fictional records only. Dates are relative to the first demo run.
BEGIN;
INSERT INTO jobs VALUES
('J201','Product Designer','Design',date('now','localtime','-25 days')),
('J202','Frontend Developer','Engineering',date('now','localtime','-20 days')),
('J203','Data Analyst','Analytics',date('now','localtime','-16 days')),
('J204','Marketing Associate','Marketing',date('now','localtime','-12 days')),
('J205','Backend Developer','Engineering',date('now','localtime','-8 days')),
('J206','UX Researcher','Design',date('now','localtime','-3 days'));

INSERT INTO candidates VALUES
('C201','Aarav Rao','aarav@example.com',date('now','localtime','-18 days')),
('C202','Nitya Menon','nitya@example.com',date('now','localtime','-16 days')),
('C203','Dev Patel','dev@example.com',date('now','localtime','-13 days')),
('C204','Maya Das','maya@example.com',date('now','localtime','-12 days')),
('C205','Neha Jain','neha@example.com',date('now','localtime','-10 days')),
('C206','Vihaan Sen','vihaan@example.com',date('now','localtime','-10 days')),
('C207','Rohan Mehta','rohan@example.com',date('now','localtime','-9 days')),
('C208','Sana Iqbal','sana@example.com',date('now','localtime','-8 days')),
('C209','Aditya Shah','aditya@example.com',date('now','localtime','-6 days')),
('C210','Isha Nair','isha@example.com',date('now','localtime','-6 days')),
('C211','Kabir Singh','kabir@example.com',date('now','localtime','-6 days')),
('C212','Meera Pillai','meera@example.com',date('now','localtime','-5 days')),
('C213','Rahul Bose','rahul@example.com',date('now','localtime','-4 days')),
('C214','Aditi Kapoor','aditi@example.com',date('now','localtime','-4 days')),
('C215','Ananya Rao','ananya@example.com',date('now','localtime','-3 days')),
('C216','Vikram Joshi','vikram@example.com',date('now','localtime','-2 days')),
('C217','Priya Sharma','priya@example.com',date('now','localtime','-1 day')),
('C218','Arjun Verma','arjun@example.com',date('now','localtime','-1 day')),
('C219','Sneha Reddy','sneha@example.com',date('now','localtime')),
('C220','Karan Malhotra','karan@example.com',date('now','localtime'));

INSERT INTO applications VALUES
('A201','C201','J201','Hired',date('now','localtime','-18 days')),
('A202','C202','J202','Rejected',date('now','localtime','-16 days')),
('A203','C203','J203','Hired',date('now','localtime','-13 days')),
('A204','C204','J204','Offer',date('now','localtime','-11 days')),
('A205','C205','J202','Interview',date('now','localtime','-10 days')),
('A206','C206','J201','Screening',date('now','localtime','-9 days')),
('A207','C207','J202','Interview',date('now','localtime','-9 days')),
('A208','C208','J204','Interview',date('now','localtime','-7 days')),
('A209','C209','J203','Interview',date('now','localtime','-6 days')),
('A210','C210','J201','Interview',date('now','localtime','-5 days')),
('A211','C211','J205','Screening',date('now','localtime','-5 days')),
('A212','C212','J204','Applied',date('now','localtime','-5 days')),
('A213','C213','J203','Screening',date('now','localtime','-4 days')),
('A214','C214','J201','Interview',date('now','localtime','-4 days')),
('A215','C215','J206','Offer',date('now','localtime','-3 days')),
('A216','C216','J205','Applied',date('now','localtime','-2 days')),
('A217','C217','J201','Interview',date('now','localtime','-1 day')),
('A218','C218','J202','Screening',date('now','localtime','-1 day')),
('A219','C219','J203','Applied',date('now','localtime')),
('A220','C220','J201','Applied',date('now','localtime')),
('A221','C211','J202','Screening',date('now','localtime')),
('A222','C215','J201','Interview',date('now','localtime'));

INSERT INTO interviews VALUES
('IV201','A217','I201',date('now','localtime') || ' 10:00','Video'),
('IV202','A207','I202',date('now','localtime') || ' 11:30','In person'),
('IV203','A209','I203',date('now','localtime') || ' 14:00','Phone'),
('IV204','A208','I201',date('now','localtime') || ' 16:30','Video'),
('IV205','A214','I202',date('now','localtime','+1 day') || ' 10:30','Phone'),
('IV206','A205','I203',date('now','localtime','+2 days') || ' 11:00','Video'),
('IV207','A210','I201',date('now','localtime','+2 days') || ' 15:00','In person'),
('IV208','A222','I201',date('now','localtime','+5 days') || ' 09:30','Video');
COMMIT;
