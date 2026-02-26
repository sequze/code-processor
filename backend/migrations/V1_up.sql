create table users (
    id serial primary key,
    login varchar(20) not null,
    password_hash varchar(250) not null
);

create table results (
    id serial primary key,
    status varchar(20) not null,
    error_message text,
    output text not null
);

create table tasks
(
    id            serial primary key,
    status        varchar(20) not null,
    compiler_name varchar(20) not null,
    program       text        not null,
    result_id     integer references results (id)
);