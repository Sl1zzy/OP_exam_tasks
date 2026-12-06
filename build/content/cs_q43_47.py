# -*- coding: utf-8 -*-
CONTENT = [
    {
        "n": 43,
        "title": "Объекты файловой системы.",
        "blocks": [
            ("lead", "Файловая система — это иерархия каталогов и файлов на носителе. В .NET с ней работают через пространство имён System.IO: статические классы выполняют разовые операции, а классы-объекты представляют конкретный файл или папку."),
            ("p", "File и Directory — статические классы: у них нет экземпляров, каждый вызов принимает путь. File.Exists, File.Copy, File.Delete, Directory.CreateDirectory, Directory.GetFiles удобны, когда операция нужна один раз. FileInfo и DirectoryInfo создаются конструктором с путём и хранят его внутри; их свойства Exists, Length, Attributes, Name, FullName, Extension читаются как обычные поля."),
            ("p", "Различие в кэшировании: File.Exists обращается к диску при каждом вызове, а FileInfo.Exists запоминает результат до вызова Refresh(). Создание FileInfo не создаёт файл на диске — конструктор только проверяет строку пути, а действуют методы Create, Delete, CopyTo и MoveTo."),
            ("p", "Path не работает с диском, он только разбирает и собирает строки: Combine, GetExtension, GetFileName, GetFullPath, GetTempPath. DriveInfo описывает диски: GetDrives(), Name, DriveType, IsReady, TotalSize, AvailableFreeSpace. Каталог обходят через GetFiles, GetDirectories или ленивый EnumerateFiles с SearchOption.AllDirectories, а атрибуты читают и меняют через перечисление FileAttributes (ReadOnly, Hidden, System)."),
            ("p", "Ошибки не подавляются: отсутствие файла даёт FileNotFoundException или DirectoryNotFoundException, нехватка прав — UnauthorizedAccessException, занятый файл — IOException, недопустимый путь — ArgumentException. Операции оборачивают в try/catch, а File.Exists проверяют заранее; это снижает число исключений, но не убирает гонку — файл может исчезнуть между проверкой и вызовом."),
            ("code", r"""using System;
using System.IO;

class Program
{
    static void Main()
    {
        DirectoryInfo dir = new DirectoryInfo("data");
        if (!dir.Exists) dir.Create();                       // создаём каталог

        string path = Path.Combine("data", "report.txt");    // путь собирает Path
        FileInfo file = new FileInfo(path);
        if (!file.Exists)                                    // свойство, а не исключение
            using (FileStream fs = file.Create()) { }        // создали и сразу закрыли

        file.Refresh();                                      // сбрасываем кэш свойств
        Console.WriteLine(file.Length);                      // размер в байтах
        Console.WriteLine(Path.GetExtension(path));          // ".txt"

        file.CopyTo(Path.Combine("data", "copy.txt"), true); // true — перезаписать
        file.MoveTo(Path.Combine("data", "old.txt"));        // перенос
        Console.WriteLine(dir.GetFiles().Length);            // файлов в каталоге
    }
}"""),
            ("def", ("FileInfo", "Класс, представляющий конкретный файл: хранит путь и даёт свойства Exists, Length, Attributes и методы CopyTo, MoveTo, Delete.")),
            ("def", ("Path", "Статический класс для операций над строкой пути (Combine, GetExtension, GetFileName); к диску не обращается.")),
            ("def", ("FileAttributes", "Перечисление с флагами атрибутов файла: ReadOnly, Hidden, System, Directory, Archive.")),
            ("b", [
                "File и Directory — статические классы для разовых операций, FileInfo и DirectoryInfo — объекты конкретного пути.",
                "File.Exists всегда идёт на диск, FileInfo.Exists кэширует ответ до Refresh().",
                "Создание FileInfo не создаёт файл, для этого нужен метод Create.",
                "Path только разбирает строки пути, DriveInfo даёт сведения о дисках.",
                "Сбои ввода-вывода — IOException, UnauthorizedAccessException — обрабатывают через try/catch.",
                "Атрибуты задают перечислением FileAttributes и методом SetAttributes.",
            ]),
        ],
    },
    {
        "n": 44,
        "title": "Байтовые потоки данных.",
        "blocks": [
            ("lead", "Байтовый поток — абстрактная последовательность байтов, которую можно читать и записывать. Базовый класс Stream описывает контракт, а FileStream и MemoryStream дают конкретный источник: файл или память."),
            ("p", "Stream объявляет Read(byte[], int, int), Write, ReadByte, WriteByte, Seek, Position, Length, Flush, Close/Dispose и свойства CanRead, CanWrite, CanSeek. Read возвращает фактическое число байт, 0 означает конец потока, ReadByte — int от 0 до 255 или -1 в конце. Потоки буферизуют данные, поэтому после записи вызывают Flush, а по завершении — Dispose через using."),
            ("p", "FileStream открывает файл. Конструктор принимает путь и FileMode: Create, CreateNew, Open, OpenOrCreate, Append, Truncate. Перегрузки добавляют FileAccess (Read, Write, ReadWrite) и FileShare (что разрешено другим процессам). Режим определяет судьбу файла, доступ — разрешённые операции; несовпадение даёт исключение."),
            ("p", "Position хранит текущую позицию, Seek(offset, SeekOrigin.Begin/Current/End) её меняет, Length возвращает размер. Копирование делают циклом: читают в буфер (например, 4096 байт) и пишут столько, сколько вернул Read, пока не придёт 0. MemoryStream хранит те же байты в памяти и удобен для промежуточной обработки."),
            ("p", "Поток — ресурс операционной системы: незакрытый FileStream держит файл и мешает удалению. using гарантирует Dispose даже при исключении, а повторный Close безопасен. Ошибки (нет файла, нет прав, файл занят) приходят как IOException и его наследники."),
            ("code", r"""using System;
using System.IO;

class Program
{
    static void Main()
    {
        byte[] data = { 10, 20, 30, 40, 50 };
        using (FileStream fs = new FileStream("bytes.bin", FileMode.Create,
                                              FileAccess.ReadWrite, FileShare.None))
        {
            fs.Write(data, 0, data.Length);        // пишем массив целиком
            fs.Flush();                            // сбрасываем буфер на диск
            fs.Seek(0, SeekOrigin.Begin);          // позиция — в начало
            Console.WriteLine("Длина: " + fs.Length);

            byte[] buffer = new byte[data.Length];
            int read = fs.Read(buffer, 0, buffer.Length); // читаем блоком
            Console.WriteLine("Прочитано байт: " + read); // обычно 5
        }                                          // using закроет поток
    }
}"""),
            ("def", ("Stream", "Абстрактный базовый класс всех потоков: задаёт чтение, запись, позицию и закрытие.")),
            ("def", ("FileStream", "Поток над файлом; режим открытия задаётся FileMode и FileAccess.")),
            ("def", ("FileMode", "Перечисление, определяющее, как открыть файл: Create, CreateNew, Open, Append и другие.")),
            ("b", [
                "Stream — абстракция, FileStream и MemoryStream — конкретные реализации.",
                "Read возвращает число реально прочитанных байт; 0 означает конец потока.",
                "FileMode задаёт судьбу файла, FileAccess — разрешённые операции, FileShare — доступ других процессов.",
                "Position, Seek и Length управляют позицией и размером потока.",
                "Поток закрывают через using, иначе файл остаётся занятым.",
            ]),
        ],
    },
    {
        "n": 45,
        "title": "Текстовые потоки данных.",
        "blocks": [
            ("lead", "Текстовый поток — надстройка над байтовым, которая переводит строки в байты и обратно по выбранной кодировке. В System.IO за это отвечают StreamReader и StreamWriter."),
            ("p", "Кодировка — правило соответствия символов байтам. Encoding.UTF8 покрывает Unicode и годится для обмена; Encoding.Default в .NET Framework — системная ANSI-кодировка (например, Windows-1251), зависящая от локали, поэтому файл, записанный с ней, на другой машине прочитается неверно. StreamWriter с Encoding.UTF8 пишет BOM; чтобы его не было, берут new UTF8Encoding(false). Неверная кодировка даёт «кракозябры», а не исключение."),
            ("p", "StreamReader: ReadLine возвращает строку без перевода строки и null в конце, ReadToEnd — весь остаток, Read — блок символов, Peek подсматривает символ, EndOfStream показывает конец. StreamWriter: Write пишет без перевода строки, WriteLine — с разделителем из свойства NewLine (в Windows CRLF). ReadLine понимает и CRLF, и LF."),
            ("p", "Оба класса буферизуют данные. AutoFlush = true заставляет StreamWriter сбрасывать буфер после каждой записи Write/WriteLine: удобно для журналов, но замедляет массовую запись. По умолчанию буфер сбрасывается при закрытии. using вызывает Dispose, тот сбрасывает буфер и освобождает файл. Отличие от байтовых потоков: текстовая обёртка работает с символами, байтовый поток — только с числами 0–255."),
            ("code", r"""using System;
using System.IO;
using System.Text;

class Program
{
    static void Main()
    {
        using (StreamWriter writer = new StreamWriter("notes.txt", false, Encoding.UTF8))
        {
            writer.AutoFlush = true;              // каждая запись сразу уходит в файл
            writer.WriteLine("Первая строка");
            writer.Write("Вторая ");
            writer.WriteLine("строка");           // WriteLine добавит перевод строки
        }

        using (StreamReader reader = new StreamReader("notes.txt", Encoding.UTF8))
        {
            string line;
            while ((line = reader.ReadLine()) != null) // null — конец файла
                Console.WriteLine(line);
        }
    }
}"""),
            ("def", ("StreamReader", "Класс для чтения символов из байтового потока с заданной кодировкой; даёт ReadLine, ReadToEnd, Read.")),
            ("def", ("StreamWriter", "Класс для записи символов в байтовый поток; даёт Write, WriteLine и свойство AutoFlush.")),
            ("def", ("Encoding", "Класс-описание кодировки символов; задаёт соответствие символов и байтов, например UTF8 или Default.")),
            ("b", [
                "Текстовый поток переводит символы в байты по кодировке и обратно.",
                "Encoding.UTF8 — переносимый выбор; Encoding.Default зависит от локали системы.",
                "ReadLine возвращает null в конце файла, ReadToEnd — весь остаток текста.",
                "AutoFlush = true сбрасывает буфер после каждой записи, но снижает скорость.",
                "using закрывает поток, сбрасывает буфер и освобождает файл.",
            ]),
        ],
    },
    {
        "n": 46,
        "title": "Двоичные потоки-обертки.",
        "blocks": [
            ("lead", "BinaryReader и BinaryWriter — обёртки над байтовым потоком, которые переводят значения типов C# в байты и обратно. Они нужны, когда файл хранит структурированные данные, а не текст."),
            ("p", "Обе обёртки принимают Stream в конструкторе и работают через него, сами они файл не открывают. BinaryWriter.Write перегружен для int, double, bool, string, byte[]; BinaryReader даёт ReadInt32, ReadDouble, ReadBoolean, ReadString, ReadBytes. Формат фиксирован: Int32 — 4 байта, Double — 8 байт по стандарту IEEE 754, Boolean — 1 байт."),
            ("p", "Числа пишутся в порядке Little-Endian — младший байт первым, что совпадает с архитектурой x86/x64. Порядок чтения обязан повторять порядок записи: после int, double и string читают ReadInt32, ReadDouble, ReadString, иначе границы полей «съедут». Строка пишется с префиксом длины в 7-битном формате, поэтому ReadString знает её размер."),
            ("p", "Конец файла проверяют свойством EndOfStream: чтение за пределами данных даёт EndOfStreamException, поэтому проверяют !br.EndOfStream или ловят исключение. Закрытие обёртки закрывает базовый поток (в .NET 4.5+ есть параметр leaveOpen). Формат удобен для своих файлов: версия в заголовке и поля в фиксированном порядке; он компактен и не зависит от локали, но нечитаем в блокноте."),
            ("code", r"""using System;
using System.IO;

class Program
{
    static void Main()
    {
        using (FileStream fs = new FileStream("point.bin", FileMode.Create, FileAccess.Write))
        using (BinaryWriter bw = new BinaryWriter(fs))   // обёртка над потоком
        {
            bw.Write(42);              // Int32 — 4 байта
            bw.Write(3.14);            // Double — 8 байт
            bw.Write("точка");         // строка с префиксом длины
        }

        using (FileStream fs = new FileStream("point.bin", FileMode.Open, FileAccess.Read))
        using (BinaryReader br = new BinaryReader(fs))
        {
            int id = br.ReadInt32();     // порядок чтения повторяет запись
            double x = br.ReadDouble();
            string name = br.ReadString();
            Console.WriteLine("{0} {1} {2}", id, x, name);
        }
    }
}"""),
            ("def", ("BinaryWriter", "Обёртка над Stream для записи значений простых типов в двоичном виде.")),
            ("def", ("EndOfStream", "Свойство BinaryReader, показывающее, достигнут ли конец потока при чтении.")),
            ("def", ("Little-Endian", "Порядок байтов, при котором младший байт числа записывается первым; стандарт для x86/x64.")),
            ("b", [
                "BinaryReader и BinaryWriter — обёртки над байтовым потоком, а не самостоятельные источники.",
                "Порядок чтения обязан совпадать с порядком записи полей.",
                "Числа хранятся в Little-Endian, строки — с префиксом длины.",
                "Конец файла определяют по EndOfStream, иначе будет EndOfStreamException.",
                "Формат компактен, но требует описания структуры и нечитаем в блокноте.",
            ]),
        ],
    },
    {
        "n": 47,
        "title": "Сериализация объектов.",
        "blocks": [
            ("lead", "Сериализация — превращение объекта в последовательность байтов или текста для сохранения в файл или передачи по сети. Десериализация восстанавливает объект с теми же значениями полей."),
            ("p", "Класс сериализуем, если помечен атрибутом [Serializable]. Сохраняются поля, включая private; свойства — только если опираются на поля. [NonSerialized] исключает поле из потока. Сериализуется весь граф объектов: связанные объекты тоже должны быть сериализуемыми, как и элементы массивов и коллекций. Статические поля не сохраняются — они принадлежат типу, а не экземпляру."),
            ("p", "BinaryFormatter пишет компактный двоичный формат с именами типов и сборок. SoapFormatter — его XML-родственник, применявшийся для SOAP. Оба устарели: BinaryFormatter опасен, так как при десериализации недоверенных данных может выполнить произвольный код, и в новых версиях .NET отключён. XmlSerializer сохраняет только public-поля и свойства, требует конструктор без параметров и безопаснее, но многословнее."),
            ("p", "Проблемы — версии и совместимость: после переименования поля или смены сборки старый файл может не прочитаться. Deserialize возвращает object, результат приводят к классу: Settings s = (Settings)bf.Deserialize(fs); неверное приведение даёт InvalidCastException. Для настроек сегодня чаще берут JSON (System.Text.Json, Newtonsoft.Json) или XML."),
            ("code", r"""using System;
using System.IO;
using System.Runtime.Serialization.Formatters.Binary;

[Serializable]
public class Settings
{
    public string UserName;
    [NonSerialized] public string Temp;   // не сохраняется
}

class Program
{
    static void Main()
    {
        Settings s = new Settings { UserName = "student" };
        BinaryFormatter bf = new BinaryFormatter();
        using (FileStream fs = new FileStream("settings.bin", FileMode.Create))
            bf.Serialize(fs, s);              // сохраняем граф объекта
        using (FileStream fs = new FileStream("settings.bin", FileMode.Open))
        {
            Settings loaded = (Settings)bf.Deserialize(fs); // приведение типа
            Console.WriteLine(loaded.UserName);
        }
    }
}"""),
            ("def", ("Сериализация", "Процесс записи состояния объекта в поток или файл в виде, пригодном для последующего восстановления.")),
            ("def", ("[Serializable]", "Атрибут, помечающий класс как допускающий двоичную сериализацию.")),
            ("def", ("XmlSerializer", "Сериализатор в XML по public-полям и свойствам; не требует [Serializable] и безопаснее BinaryFormatter.")),
            ("b", [
                "Сериализация сохраняет состояние объекта, десериализация его восстанавливает.",
                "Двоичная сериализация требует [Serializable] и сохраняет поля, включая private.",
                "[NonSerialized] исключает поле, статические поля не сохраняются.",
                "BinaryFormatter устарел и небезопасен для недоверенных данных; XmlSerializer и JSON безопаснее.",
                "После Deserialize результат приводят к нужному типу, иначе InvalidCastException.",
                "Версии класса и сборки влияют на совместимость сохранённых файлов.",
            ]),
        ],
    },
]
